"""Crypto round 12, F2: a learned cross-sectional ranker on Binance USDT-M perps, weekly (rules: PREREG.md, F2).

Each Monday: the top 100 perps by 30-day quote volume (round 10's universe rule) with at least 60 days of bars; twelve
features ranked across coins; a ridge regression (lambda 1.0, fixed) fitted on every earlier Monday whose next-week
target was known a week before this one (one-week gap), refitted every 13 weeks; target = next-week return net of the
funding a long pays, ranked across coins.
  X1: long the 10 best scores, short the 10 worst, 5% of equity each (1x gross, market neutral).
  X2: regime-conditional two-sided: BTC above its 200-day average and breadth above 50% -> long the 10 best only (10%
      each); BTC below and breadth below 50% -> short the 10 worst only; otherwise X1.
Simulator: round 11 baskets (round 10's weekly book, real funding, costs k = 1 and 2, 1x isolated shorts liquidated at
+100%). Breadth = share of the universe whose close is above its 50-day EMA, from the previous close.

  xrank.py design    walk-forward predictions 2022-01-03..2024-06-24 on round 9's design panel (< 2024-07-01)
  xrank.py holdout   ONE look per version that passed design, 2024-07-01..2026-10-26 (refuses a second look)
"""
from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
_spec = importlib.util.spec_from_file_location("b11", ROOT / "scripts/research/crypto_round11/baskets/lib.py")
b11 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(b11)
xs = b11.xs
OUT = ROOT / "data" / "results" / "research" / "crypto_round12" / "xrank"
OUT.mkdir(parents=True, exist_ok=True)
FIRST_PRED = pd.Timestamp("2022-01-03", tz="UTC")
HOLD_LO = pd.Timestamp("2024-07-01", tz="UTC")
FEATS = ["r7", "r28s1", "r84s7", "vol28", "max28", "fund7", "volratio", "log_age", "beta90", "resid28", "dist90",
         "amihud28"]
LAM, REFIT, TOP, NLEG = 1.0, 13, 100, 10


def _rank(x: np.ndarray) -> np.ndarray:
    """Cross-sectional rank in [-0.5, 0.5]; NaN -> 0 (the median)."""
    out = np.zeros(len(x))
    ok = np.isfinite(x)
    if ok.sum() > 1:
        r = pd.Series(x[ok]).rank().to_numpy()
        out[ok] = (r - 1) / (ok.sum() - 1) - 0.5
    return out


class Panel:
    def __init__(self, D):
        self.D = D
        C = D.Cf
        self.lr = np.vstack([np.full(D.M, np.nan), np.log(C[1:] / C[:-1])])  # daily log return, day d = close d / close d-1
        self.lr[~np.isfinite(D.C)] = np.nan
        self.first = b11.first_day(D)
        self.ema50 = pd.DataFrame(C).ewm(span=50, adjust=False, min_periods=50).mean().to_numpy()
        btc = C[:, D.btc]
        self.btc200 = pd.Series(btc).rolling(200, min_periods=200).mean().to_numpy()

    def features(self, t: int, cols: np.ndarray) -> np.ndarray:
        D, C, lr = self.D, self.D.Cf, self.lr
        b = D.btc
        r = lambda a, z: C[t - a, cols] / C[t - z, cols] - 1
        L = lr[t - 90:t][:, cols]
        Lb = lr[t - 90:t, b]
        with np.errstate(all="ignore"):
            okb = np.isfinite(Lb)
            beta = np.array([np.nan if (m := okb & np.isfinite(L[:, j])).sum() < 60 else
                             np.cov(L[m, j], Lb[m])[0, 1] / np.var(Lb[m], ddof=1) for j in range(len(cols))])
            L28, Lb28 = L[-28:], Lb[-28:]
            resid = np.nansum(L28 - beta * Lb28[:, None], axis=0)
            qv = D.QV[t - 28:t][:, cols]
            fs, fk = D.FS[t - 7:t][:, cols].sum(0), D.FK[t - 7:t][:, cols].sum(0)
            age = np.asarray(b11.age_days(D, t, self.first[cols]), float)
            ret = np.expm1(L28)
            f = {
                "r7": r(1, 8), "r28s1": r(2, 29), "r84s7": r(8, 85),
                "vol28": np.nanstd(L28, axis=0, ddof=1), "max28": np.nanmax(ret, axis=0),
                "fund7": np.where(fk > 0, fs / np.maximum(fk, 1), np.nan),
                "volratio": D.QV[t - 7:t][:, cols].mean(0) / np.maximum(qv.mean(0), 1e-9),
                "log_age": np.log(np.maximum(age, 1)), "beta90": beta, "resid28": resid,
                "dist90": C[t - 1, cols] / np.nanmax(C[t - 90:t][:, cols], axis=0) - 1,
                "amihud28": np.log(np.nanmean(np.abs(ret) / np.maximum(qv, 1.0), axis=0) + 1e-18),
            }
        return np.column_stack([_rank(f[k]) for k in FEATS])

    def universe(self, t: int) -> np.ndarray:
        cols = xs.universe(self.D, t, TOP)
        return cols[np.isfinite(self.D.C[t - 60:t, cols]).sum(0) >= 55]  # at least 60 days of bars (5 holes allowed)

    def target(self, t: int, cols: np.ndarray) -> np.ndarray | None:
        D = self.D
        if t + 7 >= D.N:
            return None
        ret = D.Cf[t + 6, cols] / D.O[t, cols] - 1  # open of day t to the close of day t+6 (the next Monday's open)
        fund = np.nansum(D.F[t:t + 7][:, cols], axis=0)  # a long pays a positive rate
        return _rank(ret - fund)

    def regime(self, t: int) -> str:
        D = self.D
        cols = xs.universe(D, t, TOP)
        up = D.Cf[t - 1, D.btc] > self.btc200[t - 1]
        br = float(np.nanmean(D.Cf[t - 1, cols] > self.ema50[t - 1, cols]))
        if up and br > 0.5:
            return "up"
        if (not up) and br < 0.5:
            return "down"
        return "mixed"


def walk(D, lo: pd.Timestamp, hi: pd.Timestamp) -> dict:
    """Walk-forward weights for X1 and X2 on rebalances in [lo, hi)."""
    P = Panel(D)
    allreb = D.mondays(pd.Timestamp("2020-02-03", tz="UTC"), hi)
    rows: dict[int, tuple] = {}
    reb = [t for t in allreb if D.days[t] >= lo and t + 7 < D.N]
    W1, W2, regimes = np.zeros((len(reb), D.M)), np.zeros((len(reb), D.M)), []
    w, fitted_at = None, -999
    for i, t in enumerate(reb):
        if w is None or i - fitted_at >= REFIT:
            Xs, ys = [], []
            for s in allreb:
                if s + 14 > t:  # target of week s known at s+7; one more week of gap
                    break
                if s < 90:  # the features look back 90 days; the panel starts 2020-01-01
                    continue
                if s not in rows:
                    cols = P.universe(s)
                    y = P.target(s, cols)
                    rows[s] = (P.features(s, cols), y)
                X, y = rows[s]
                if y is not None:
                    Xs.append(X)
                    ys.append(y)
            X, y = np.vstack(Xs), np.concatenate(ys)
            w = np.linalg.solve(X.T @ X + LAM * np.eye(X.shape[1]), X.T @ y)
            fitted_at = i
        cols = P.universe(t)
        sc = P.features(t, cols) @ w
        o = np.argsort(-sc)
        top, bot = cols[o[:NLEG]], cols[o[-NLEG:]]
        W1[i, top], W1[i, bot] = 0.5 / NLEG, -0.5 / NLEG
        g = P.regime(t)
        regimes.append(g)
        if g == "up":
            W2[i, top] = 1.0 / NLEG
        elif g == "down":
            W2[i, bot] = -1.0 / NLEG
        else:
            W2[i] = W1[i]
    return {"reb": np.array(reb), "W1": W1, "W2": W2, "regimes": regimes, "w_last": w.tolist()}


def evaluate(D, wk: dict, name: str, coin_check: bool) -> dict:
    W = wk[name]
    reb = wk["reb"]
    r1 = b11.simulate(D, reb, W, k=1.0, track=True)
    r2 = b11.simulate(D, reb, W, k=2.0)
    m1, m2 = xs.metrics(D, r1, detail=True), xs.metrics(D, r2)
    out = {"m1": m1, "m2": {k: m2[k] for k in ("sharpe", "total_pct", "max_dd_pct", "t_weeks")},
           "liq": b11.liq_summary(D, r1)}
    if coin_check:
        best = b11.best_coins(D, r1, 10)
        D2 = b11.without(D, best)
        lo, hi = D.days[reb[0]], D.days[reb[-1]] + pd.Timedelta("1D")
        wk2 = walk(D2, lo, hi)
        out["without_10_best"] = {"coins": [D.syms[c] for c in best],
                                  "sharpe": xs.metrics(D2, b11.simulate(D2, wk2["reb"], wk2[name], k=1.0))["sharpe"]}
    return out


def design() -> None:
    D = b11.load(xs.CUT)
    wk = walk(D, FIRST_PRED, xs.CUT)
    res = {"regimes": pd.Series(wk["regimes"]).value_counts().to_dict(), "weights_last": dict(zip(FEATS, wk["w_last"]))}
    for name in ("W1", "W2"):
        e = evaluate(D, wk, name, coin_check=True)
        m1 = e["m1"]
        yrs = m1["by_year"]
        e["design_pass"] = {"sharpe_1x_ge_1": m1["sharpe"] >= 1.0, "sharpe_2x_ge_0.5": e["m2"]["sharpe"] >= 0.5,
                            "without10_ge_0.5": e["without_10_best"]["sharpe"] >= 0.5,
                            "no_year_below_-10": all(v["ret_pct"] >= -10 for v in yrs.values())}
        e["design_pass"]["all"] = all(e["design_pass"].values())
        res[name] = e
        print(name, {k: (round(v, 3) if isinstance(v, float) else v) for k, v in m1.items()
                     if k in ("weeks", "sharpe", "t_weeks", "total_pct", "max_dd_pct")}, "2x", e["m2"], "w/o10",
              e["without_10_best"]["sharpe"], "years", {y: v["ret_pct"] for y, v in yrs.items()}, e["design_pass"],
              flush=True)
    (OUT / "design.json").write_text(json.dumps(res, indent=1, default=float))


def holdout() -> None:
    flag = OUT / "holdout.json"
    if flag.exists():
        raise SystemExit("the F2 holdout look is spent (holdout.json exists)")
    des = json.loads((OUT / "design.json").read_text())
    names = [n for n in ("W1", "W2") if des[n]["design_pass"]["all"]]
    if not names:
        raise SystemExit("no version passed design: no holdout look (PREREG F2)")
    D = b11.load(b11.FULL_END)
    wk = walk(D, HOLD_LO, b11.FULL_END)
    res = {}
    for name in names:
        e = evaluate(D, wk, name, coin_check=True)
        m1 = e["m1"]
        e["holdout_pass"] = {"sharpe_1x_ge_1": m1["sharpe"] >= 1.0, "sharpe_2x_ge_0.5": e["m2"]["sharpe"] >= 0.5,
                             "without10_ge_0.5": e["without_10_best"]["sharpe"] >= 0.5, "t_ge_2.5": m1["t_weeks"] >= 2.5,
                             "dd_ge_-25": m1["max_dd_pct"] >= -25,
                             "ratio_ge_0.5": m1["sharpe"] / max(des[name]["m1"]["sharpe"], 1e-9) >= 0.5}
        res[name] = e
    flag.write_text(json.dumps(res, indent=1, default=float))
    print(json.dumps({n: {"m1": {k: res[n]["m1"][k] for k in ("sharpe", "t_weeks", "total_pct", "max_dd_pct")},
                          "pass": res[n]["holdout_pass"]} for n in res}, default=float))


if __name__ == "__main__":
    {"design": design, "holdout": holdout}[sys.argv[1]]()
