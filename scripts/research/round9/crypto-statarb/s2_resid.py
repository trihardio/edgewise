"""S2 residual stat arb after Avellaneda and Lee (2010), Quantitative Finance 10(7), on Binance USDT-M perps, daily.

Fixed before the run (2026-12-05, task brief + the choices the brief left open, written here first):
- Each daily close t: the PIT top 40 = the 40 perps with the most quote volume over t-29..t. BTC and ETH are the
  factors, not traded. A coin needs closes on all of t-60..t (60 simple returns).
- Regress the coin's 60 returns on [1, BTC return, ETH return] (OLS). X = cumulative sum of the 60 residuals. AR(1)
  X[k+1] = a + b X[k] + zeta by OLS; valid only when 0 < b < 1. kappa = -ln b per day, mean-reversion time 1/kappa;
  m = a / (1 - b); sd_eq = sqrt(var(zeta, ddof 0) / (1 - b^2)); s = (X_last - m) / sd_eq (X_last is 0 by construction,
  so s = -m / sd_eq, as in the paper; no cross-sectional centring of m).
- Open only when 1/kappa < 30 days: long coin + short beta-weighted BTC/ETH when s < -1.25, short coin + long hedge
  when s > 1.25. Close the long when s > -0.5, the short when s < 0.75 (s refitted every day; a day without a valid
  fit holds). A position whose coin leaves the top 40 is still managed. A coin whose data end (delisted) closes at its
  last close (stale). Same-close close-and-reopen the other way is allowed (two trades).
- Each position: coin weight 1, hedge -beta_BTC and -beta_ETH (betas of the entry signal day, never rebalanced), scaled
  to 2.5% of capital gross (1/40). Hedges are traded per position, not netted across positions (costs: conservative).
- Fills at the next open; lib.trade_pnl costs and real funding on all three legs. Design = entry fill before
  2024-07-01; trades open at the cut are closed at the 2024-06-30 close (flagged stale).
- Control: each real trade's entry and exit days with a random coin from that day's tradeable set (top 40, valid fit,
  1/kappa < 30) and a random side, hedged with that coin's own betas of the day; 200 draws, seed 7.

  .venv/bin/python -I scripts/research/round9/crypto-statarb/s2_resid.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib  # noqa: E402

WIN, TOPN, GROSS, TAU_MAX = 60, 40, 1 / 40, 30.0
S_BO, S_SO, S_BC, S_SC = -1.25, 1.25, -0.5, 0.75
SIGN, NAME = 1, "s2"  # s3_mirror.py sets -1, "s3": same signal days, traded side flipped


def fit_day(P: lib.Panel, R: np.ndarray, t: int, cols: np.ndarray, leak: int = 0) -> dict[int, tuple]:
    """{coin: (s, beta_btc, beta_eth, valid, tau)} from returns t-59..t (leak > 0 shifts the window forward: test only)."""
    lo, hi = t - WIN + 1 + leak, t + 1 + leak
    Y = R[lo:hi][:, cols]
    ok = np.isfinite(Y).all(axis=0)
    out: dict[int, tuple] = {}
    if not ok.any():
        return out
    b, h = P.col["BTCUSDT"], P.col["ETHUSDT"]
    X = np.column_stack([np.ones(WIN), R[lo:hi, b], R[lo:hi, h]])
    if not np.isfinite(X).all():
        return out
    cols, Y = cols[ok], Y[:, ok]
    coef, *_ = np.linalg.lstsq(X, Y, rcond=None)
    E = Y - X @ coef
    Xc = np.cumsum(E, axis=0)
    xp, xn = Xc[:-1], Xc[1:]
    mp_, mn_ = xp.mean(axis=0), xn.mean(axis=0)
    bb = ((xp - mp_) * (xn - mn_)).sum(axis=0) / ((xp - mp_) ** 2).sum(axis=0)
    aa = mn_ - bb * mp_
    zeta = xn - aa - bb * xp
    valid = (bb > 0) & (bb < 1)
    with np.errstate(all="ignore"):
        m = aa / (1 - bb)
        sd_eq = np.sqrt(zeta.var(axis=0) / (1 - bb ** 2))
        s = (Xc[-1] - m) / sd_eq
        tau = -1 / np.log(bb)
    for j, c in enumerate(cols):
        out[int(c)] = (float(s[j]), float(coef[1, j]), float(coef[2, j]), bool(valid[j] and np.isfinite(s[j])),
                       float(tau[j]))
    return out


def legs(P: lib.Panel, c: int, side: int, bB: float, bE: float) -> list[tuple[int, float]]:
    w = side * GROSS / (1 + abs(bB) + abs(bE))
    return [(c, w), (P.col["BTCUSDT"], -bB * w), (P.col["ETHUSDT"], -bE * w)]


def returns(P: lib.Panel) -> np.ndarray:
    R = np.full_like(P.C, np.nan)
    R[1:] = P.C[1:] / P.C[:-1] - 1
    return R


def simulate(P: lib.Panel, leak: int = 0) -> tuple[list[dict], dict[int, list]]:
    R = returns(P)
    qv30 = pd.DataFrame(P.QV).rolling(30, min_periods=30).sum().to_numpy()
    fac = {P.col["BTCUSDT"], P.col["ETHUSDT"]}
    pos: dict[int, dict] = {}
    trades: list[dict] = []
    pools: dict[int, list] = {}                                   # t -> tradeable [(coin, bB, bE)] for the control
    for t in range(WIN, P.N - leak):
        v = np.nan_to_num(qv30[t], nan=-1)
        top = [int(c) for c in np.argsort(-v, kind="stable")[:TOPN] if v[c] > 0]
        cols = np.array(sorted((set(top) - fac) | set(pos)), int)
        fits = fit_day(P, R, t, cols, leak)
        for c in list(pos):
            p = pos[c]
            reason = None
            if P.last[c] < t:
                reason, x = "delist", P.last[c] + 1
            elif c in fits and fits[c][3]:
                s = fits[c][0]
                if (p["side"] == 1 and s > S_BC) or (p["side"] == -1 and s < S_SC):
                    reason, x = "signal", t + 1
            if reason:
                trades.append({**p, "x": x, "ts": t, "reason": reason})
                del pos[c]
        pool = []
        for c in top:
            if c in fac or c not in fits:
                continue
            s, bB, bE, ok, tau = fits[c]
            if not (ok and tau < TAU_MAX):
                continue
            pool.append((c, bB, bE))
            if c in pos or t + 1 >= P.N:
                continue
            side = 1 if s < S_BO else -1 if s > S_SO else 0
            if side and np.isfinite(P.O[t + 1, [c, *fac]]).all():
                pos[c] = {"c": c, "side": side, "bB": bB, "bE": bE, "s0": s, "t": t, "e": t + 1}
        pools[t] = pool
    for p in pos.values():
        trades.append({**p, "x": P.N, "ts": P.N, "reason": "cut"})
    return trades, pools


def price(P: lib.Panel, trades: list[dict], k: float, lo: int = 0, hi: int | None = None):
    hi = P.N if hi is None else hi
    daily = np.zeros(P.N)
    rows = []
    for tr in trades:
        if not lo <= tr["e"] < hi:
            continue
        side = SIGN * tr["side"]
        g, c, f, st = lib.trade_pnl(P, legs(P, tr["c"], side, tr["bB"], tr["bE"]), tr["e"], tr["x"], k, daily)
        rows.append({**tr, "side": side, "g": GROSS, "gross": g, "cost": c, "fund": f, "net": g - c + f, "stale": st})
    return pd.DataFrame(rows), daily


def control(P: lib.Panel, trades: list[dict], pools: dict[int, list], start: int, draws: int = 200, seed: int = 7,
            lo: int = 0, hi: int | None = None) -> tuple[np.ndarray, np.ndarray]:
    hi = P.N if hi is None else hi
    rng = np.random.default_rng(seed)
    real = [tr for tr in trades if lo <= tr["e"] < hi]
    means, shs = np.empty(draws), np.empty(draws)
    for d in range(draws):
        daily = np.zeros(P.N)
        nets = []
        for tr in real:
            pool = pools[tr["t"]]
            for _ in range(1000):
                c, bB, bE = pool[rng.integers(len(pool))]
                if np.isfinite(P.O[tr["e"], c]):
                    break
            side = 1 if rng.random() < 0.5 else -1
            g, cs, f, _ = lib.trade_pnl(P, legs(P, c, side, bB, bE), tr["e"], tr["x"], 1.0, daily)
            nets.append((g - cs + f) / GROSS)
        means[d] = np.mean(nets)
        shs[d] = lib.sharpe(daily[start:hi])
    return means, shs


def run(tag: str = "design", end: pd.Timestamp = lib.CUT, lo_ts: pd.Timestamp | None = None) -> dict:
    P = lib.Panel(end, tag)
    trades, pools = simulate(P)
    lo = 0 if lo_ts is None else int(P.days.searchsorted(lo_ts))
    hi = P.N if tag != "design" else int(P.days.searchsorted(lib.CUT))
    start = WIN + 1 if lo == 0 else lo
    res = {"mean_tradeable_per_day": float(np.mean([len(v) for t, v in pools.items() if t + 1 >= max(lo, start)]))}
    for k in (1.0, 2.0):
        T, daily = price(P, trades, k, lo, hi)
        res[f"{k:g}x"] = lib.summarize(T, daily, P.days, start, hi)
        if k == 1.0 and len(T):
            res["1x"]["exit_reasons"] = T["reason"].value_counts().to_dict()
            res["1x"]["sides"] = T["side"].value_counts().to_dict()
            res["1x"]["coins_distinct"] = int(T["c"].nunique())
            res["1x"]["max_open"] = int(max(((T["e"] <= d) & (T["x"] > d)).sum() for d in range(start, hi)))
            res["1x"]["by_side_mean_net_bps"] = {int(s): float((g["net"] / g["g"]).mean() * 1e4)
                                                 for s, g in T.groupby("side")}
            res["1x"]["funding_gap_leg_days"] = int(sum(
                (np.isnan(P.F[tr["e"]:min(tr["x"], P.N), tr["c"]]) & ~np.isnan(P.C[tr["e"]:min(tr["x"], P.N), tr["c"]])).sum()
                for tr in T.to_dict("records")))
            T.assign(sym=[P.syms[c] for c in T["c"]], entry=P.days[T["e"]].date).to_csv(
                lib.OUT / f"{NAME}_trades_{tag}.csv", index=False)
    m, s = control(P, trades, pools, start, lo=lo, hi=hi)
    res["control"] = {"draws": 200, "seed": 7, "mean_net_bps_median": float(np.median(m) * 1e4),
                      "mean_net_bps_p95": float(np.percentile(m, 95) * 1e4),
                      "sharpe_median": float(np.median(s)), "sharpe_p95": float(np.percentile(s, 95)),
                      "real_pct_mean": float((m < res["1x"]["mean_net_bps"] / 1e4).mean() * 100),
                      "real_pct_sharpe": float((s < res["1x"]["sharpe"]).mean() * 100)}
    return res


if __name__ == "__main__":
    out = run()
    (lib.OUT / "s2_design.json").write_text(json.dumps(out, indent=1, default=str))
    o = out["1x"]
    print(json.dumps({k: o.get(k) for k in ("trades", "entry_days", "win_rate", "mean_net_bps", "sharpe", "max_dd_pct")}))
    print("2x", json.dumps({k: out["2x"].get(k) for k in ("mean_net_bps", "sharpe")}), "control", json.dumps(out["control"]))
