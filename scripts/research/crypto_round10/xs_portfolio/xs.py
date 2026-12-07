"""Crypto round 10, xs_portfolio: weekly long-short baskets on Binance USDT-M perps (shared code).

Rules fixed before any return was computed: data/results/research/crypto_round10/xs_portfolio/predeclared.md.

Data (read-only):
  round 9 daily perp panel  data/results/research/round9/crypto-statarb/panel_design.parquet (built by
      scripts/research/round9/crypto-statarb/lib.py:build_panel from data/cache/binance_vision/perp_1h, zero-volume
      hours dropped, the 2022 archive holes gap-filled; `fund` = settlements in (open_d, open_d+1], for P&L)
  funding settlements      data/cache/binance_vision/funding_archive|funding/<SYM>.parquet (signal funding is binned
      by the UTC day of the settlement, so a Monday 00:00 settlement never enters that Monday's signal)
Design guard: every array is cut < 2024-07-01 and asserted (Data(end=CUT)). Only holdout.py passes a later end.
"""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[4]
R9DIR = ROOT / "scripts" / "research" / "round9" / "crypto-statarb"
_spec = importlib.util.spec_from_file_location("r9lib", R9DIR / "lib.py")
r9 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(r9)

CACHE = r9.CACHE
OUT = ROOT / "data" / "results" / "research" / "crypto_round10" / "xs_portfolio"
OUT.mkdir(parents=True, exist_ok=True)
CUT = r9.CUT                                   # 2024-07-01 UTC
FULL_END = r9.FULL_END                         # 2026-11-01 UTC (perp_1h ends 2026-10-31 23:00)
HALF = pd.Timestamp("2022-07-01", tz="UTC")
FIRST_REB = pd.Timestamp("2020-02-03", tz="UTC")
INDEX_PERPS = {"FOOTBALLUSDT", "BLUEBIRDUSDT", "DOTECOUSDT"}
DEFAULT_FUND_DAY = 0.0003                      # 0.01% per 8 h against the position when no settlement is recorded


def _signal_funding(syms: list[str], days: pd.DatetimeIndex, end: pd.Timestamp) -> tuple[np.ndarray, np.ndarray]:
    """(sum of rates, number of settlements) per UTC day of the settlement time, settlements < end only."""
    S = np.zeros((len(days), len(syms)))
    K = np.zeros((len(days), len(syms)))
    for j, s in enumerate(syms):
        parts = [pd.read_parquet(f)["rate"] for sub in ("funding_archive", "funding")
                 if (f := CACHE / sub / f"{s}.parquet").exists()]
        if not parts:
            continue
        r = pd.concat(parts)
        r = r[r.index < end]
        r = r[~r.index.duplicated(keep="first")]
        assert r.empty or r.index.max() < end
        g = r.groupby(r.index.floor("D"))
        S[:, j] = g.sum().reindex(days).fillna(0).to_numpy()
        K[:, j] = g.size().reindex(days).fillna(0).to_numpy()
    return S, K


class Data:
    """Daily arrays, rows = UTC days, columns = coin perps."""

    def __init__(self, end: pd.Timestamp = CUT, arrays: dict | None = None):
        if arrays is not None:                     # synthetic test data
            self.__dict__.update(arrays)
            self.N, self.M = self.O.shape
            self.Cf = pd.DataFrame(self.C).ffill().to_numpy()
            return
        if end == CUT:
            p = pd.read_parquet(r9.OUT / "panel_design.parquet")
        else:
            f = OUT / "panel_full.parquet"             # written by holdout.py only, after a version is frozen
            if not f.exists():
                raise SystemExit("panel_full.parquet missing: holdout.py builds it")
            p = pd.read_parquet(f)
        p = p[p.index < end]
        assert p.index.max() < end, "holdout guard"
        syms = [s for s in p["close"].columns if s not in INDEX_PERPS]
        self.days = p.index
        self.syms = syms
        self.O = p["open"][syms].to_numpy(float)
        self.C = p["close"][syms].to_numpy(float)
        self.QV = p["qv"][syms].fillna(0).to_numpy(float)
        self.F = p["fund"][syms].to_numpy(float)             # NaN = no settlement recorded that holding day
        self.Cf = p["close"][syms].ffill().to_numpy(float)
        self.N, self.M = self.O.shape
        self.cost = np.array([r9.side_cost(s) for s in syms])
        sf = OUT / f"fund_signal_{'design' if end == CUT else 'full'}.npz"
        if sf.exists():
            z = np.load(sf, allow_pickle=True)
            assert list(z["syms"]) == syms and len(z["S"]) == self.N
            self.FS, self.FK = z["S"], z["K"]
        else:
            self.FS, self.FK = _signal_funding(syms, self.days, end)
            np.savez(sf, S=self.FS, K=self.FK, syms=np.array(syms))
        self.end = end

    def mondays(self, lo: pd.Timestamp, hi: pd.Timestamp) -> np.ndarray:
        d = self.days
        return np.where((d.dayofweek == 0) & (d >= lo) & (d < hi))[0]


# ── universe and signals ───────────────────────────────────────────────────────────────────────────────────────────
def universe(D: Data, t: int, n: int) -> np.ndarray:
    """Top n coins by quote volume over days t-30..t-1, with a close on each of those 30 days and a bar on day t."""
    assert t >= 30
    ok = np.isfinite(D.C[t - 30:t]).all(axis=0) & np.isfinite(D.O[t])
    v = np.where(ok, D.QV[t - 30:t].sum(axis=0), -1.0)
    order = np.argsort(-v, kind="stable")
    return np.array([c for c in order[:n] if v[c] > 0], int)


def sig_funding(D: Data, t: int, cols: np.ndarray, days: int, leak: int = 0) -> tuple[np.ndarray, np.ndarray]:
    """Sum of funding settled in [t-days, t) (UTC days of the settlement), and whether any settlement exists."""
    lo, hi = t - days + leak, t + leak
    return D.FS[lo:hi, cols].sum(axis=0), D.FK[lo:hi, cols].sum(axis=0) > 0


def sig_return(D: Data, t: int, cols: np.ndarray, days: int, skip: int = 0, leak: int = 0) -> np.ndarray:
    """close(t-1-skip) / close(t-1-skip-days) - 1 (leak > 0 moves both ends forward: test only)."""
    a, b = t - 1 - skip + leak, t - 1 - skip - days + leak
    return D.C[a, cols] / D.C[b, cols] - 1


def basket(score: np.ndarray, cols: np.ndarray, n_leg: int, low_long: bool, M: int) -> np.ndarray:
    """Dollar-neutral equal weights: +0.5/n on one end of the ranking, -0.5/n on the other; ties by column order."""
    w = np.zeros(M)
    if len(cols) < 2 * n_leg:
        return w
    order = np.argsort(score, kind="stable")              # ascending
    lo, hi = cols[order[:n_leg]], cols[order[-n_leg:]]
    longs, shorts = (lo, hi) if low_long else (hi, lo)
    w[longs] = 0.5 / n_leg
    w[shorts] = -0.5 / n_leg
    return w


def targets(D: Data, reb: np.ndarray, v: dict, leak: int = 0) -> tuple[np.ndarray, list[np.ndarray]]:
    """Weights per rebalance for a base version; also the ranked pool per rebalance (for the random control)."""
    W = np.zeros((len(reb), D.M))
    pools = []
    for i, t in enumerate(reb):
        cols = universe(D, t, v["top"])
        if v["kind"] == "P1":
            s, has = sig_funding(D, t, cols, v["days"], leak)
            cols, s = cols[has], s[has]
            W[i] = basket(s, cols, v["top"] // 3, True, D.M)
        else:
            s = sig_return(D, t, cols, v["days"], v.get("skip", 0), leak)
            ok = np.isfinite(s)
            cols, s = cols[ok], s[ok]
            W[i] = basket(s, cols, v["top"] // 5, False, D.M)
        pools.append(cols)
    return W, pools


# ── simulator ──────────────────────────────────────────────────────────────────────────────────────────────────────
def simulate(D: Data, reb: np.ndarray, W: np.ndarray, k: float = 1.0, track: bool = False) -> dict:
    """Weekly rebalanced book, marked daily. Fill at the open of each rebalance day; turnover cost on every coin's
    |target - drifted notional|; real funding per day on |qty x day open| (NaN record = 0.03% a day against);
    a held coin with no bar on a day is closed at its previous close with exit costs. Equity starts at 1."""
    O, C, F = D.O, D.C, D.F
    N, M = D.N, D.M
    cost = D.cost * k
    q = np.zeros(M)
    E = 1.0
    eq = np.full(N, np.nan)
    eopen = np.zeros(len(reb))
    turn = np.zeros(len(reb))
    gross = np.zeros(len(reb))
    rmap = {int(t): i for i, t in enumerate(reb)}
    if track:
        cp, cf, cc = np.zeros(M), np.zeros(M), np.zeros(M)       # price, funding, cost in return units
        wk = np.zeros((len(reb), M))                            # per coin per week: net P&L (capital units)
        wn = np.zeros((len(reb), M))                            # per coin per week: signed notional at the rebalance
    i_cur = -1
    for d in range(int(reb[0]), N):
        held = q != 0
        if d > reb[0] and held.any():
            miss = held & ~np.isfinite(O[d])
            if miss.any():
                c_vec = np.abs(q[miss] * C[d - 1, miss]) * cost[miss]
                E -= c_vec.sum()
                if track:
                    cc[miss] += c_vec / (E + c_vec.sum())
                    wk[i_cur, miss] -= c_vec
                q[miss] = 0.0
                held = q != 0
        i = rmap.get(d)
        if i is not None:
            if d > reb[0] and held.any():
                pv = np.zeros(M)
                pv[held] = q[held] * (O[d, held] - C[d - 1, held])
                E0 = E
                E += pv.sum()
                if track:
                    cp += pv / E0
                    wk[i_cur] += pv
            eopen[i] = E
            n = W[i] * E
            assert np.isfinite(O[d, n != 0]).all()
            cur = np.zeros(M)
            cur[held] = q[held] * O[d, held]
            delta = np.abs(n - cur)
            c_vec = delta * cost
            turn[i] = delta.sum() / E
            gross[i] = np.abs(n).sum() / E
            E0 = E
            E -= c_vec.sum()
            if track:
                cc += c_vec / E0
                wn[i] = n
                # entry-side cost to this week's row, exit of a dropped coin to its last week's row
                drop = (n == 0) & (cur != 0)
                wk[i, ~drop] -= c_vec[~drop]
                if i > 0:
                    wk[i - 1, drop] -= c_vec[drop]
            q = np.zeros(M)
            nz = n != 0
            q[nz] = n[nz] / O[d, nz]
            i_cur = i
            held = nz
            pv = np.zeros(M)
            pv[held] = q[held] * (C[d, held] - O[d, held])
        else:
            pv = np.zeros(M)
            if held.any():
                pv[held] = q[held] * (C[d, held] - C[d - 1, held])
        fv = np.zeros(M)
        if held.any():
            notional = np.abs(q[held] * O[d, held])
            rate = F[d, held]
            f = np.where(np.isfinite(rate), -np.sign(q[held]) * notional * np.nan_to_num(rate), -notional * DEFAULT_FUND_DAY)
            if k != 1.0:
                f = np.where(f < 0, k * f, f)
            fv[held] = f
        assert np.isfinite(pv).all() and np.isfinite(fv).all()
        E0 = E
        E += pv.sum() + fv.sum()
        if track and held.any():
            cp += pv / E0
            cf += fv / E0
            wk[i_cur] += pv + fv
        eq[d] = E
    wr = np.append(eopen[1:], eq[N - 1]) / eopen - 1
    out = {"reb": reb, "eq": eq, "wr": wr, "turn": turn, "gross": gross}
    if track:
        out.update(cp=cp, cf=cf, cc=cc, wk=wk, wn=wn)
    return out


def daily_returns(run: dict) -> np.ndarray:
    eq = run["eq"]
    s = int(run["reb"][0])
    e = eq[s:]
    prev = np.concatenate([[1.0], e[:-1]])
    r = np.full(len(eq), np.nan)
    r[s:] = e / prev - 1
    return r


def trailing_sigma(dr: np.ndarray, t: int) -> float:
    w = dr[t - 30:t]
    return float(np.std(w, ddof=1) * np.sqrt(365)) if t >= 30 and np.isfinite(w).all() else np.nan


def vol_scale(D: Data, reb: np.ndarray, W: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """min(1, target / sigma_t): sigma_t from the unscaled book's daily net returns (1x costs) over t-30..t-1,
    target = median of sigma at all earlier rebalances (>= 4 values, else scale 1)."""
    dr = daily_returns(simulate(D, reb, W, 1.0))
    sig = np.array([trailing_sigma(dr, int(t)) for t in reb])
    s = np.ones(len(reb))
    for i in range(len(reb)):
        past = sig[:i][np.isfinite(sig[:i])]
        if np.isfinite(sig[i]) and len(past) >= 4 and sig[i] > 0:
            s[i] = min(1.0, float(np.median(past)) / sig[i])
    return W * s[:, None], s


def equal_risk(D: Data, reb: np.ndarray, W1: np.ndarray, W2: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """a_k = (1/sigma_k) / sum(1/sigma_j), sigma from each sleeve's own unscaled daily returns over t-30..t-1."""
    d1 = daily_returns(simulate(D, reb, W1, 1.0))
    d2 = daily_returns(simulate(D, reb, W2, 1.0))
    a = np.full(len(reb), 0.5)
    for i, t in enumerate(reb):
        s1, s2 = trailing_sigma(d1, int(t)), trailing_sigma(d2, int(t))
        if np.isfinite(s1) and np.isfinite(s2) and s1 > 0 and s2 > 0:
            a[i] = (1 / s1) / (1 / s1 + 1 / s2)
    return a[:, None] * W1 + (1 - a[:, None]) * W2, a


def leg(W: np.ndarray, side: int) -> np.ndarray:
    """One side of the book alone, renormalised to 1x gross."""
    X = np.where(W * side > 0, W, 0.0)
    g = np.abs(X).sum(axis=1, keepdims=True)
    return np.divide(X, g, out=np.zeros_like(X), where=g > 0)


# ── metrics ────────────────────────────────────────────────────────────────────────────────────────────────────────
def _cum(r: np.ndarray) -> float:
    return float(np.prod(1 + r) - 1) if len(r) else 0.0


def sharpe_w(wr: np.ndarray) -> float:
    s = wr.std(ddof=1)
    return float(wr.mean() / s * np.sqrt(52)) if len(wr) > 2 and s > 0 else 0.0


def metrics(D: Data, run: dict, detail: bool = False) -> dict:
    reb, wr, eq = run["reb"], run["wr"], run["eq"]
    days = D.days
    rd = days[reb]
    dr = daily_returns(run)
    s0 = int(reb[0])
    e = eq[s0:]
    peak = np.maximum.accumulate(np.concatenate([[1.0], e]))[1:]
    dd = float((e / peak - 1).min() * 100)
    sd = np.nanstd(dr[s0:], ddof=1)
    out = {"weeks": int(len(wr)), "sharpe": sharpe_w(wr), "sharpe_daily": float(np.nanmean(dr[s0:]) / sd * np.sqrt(365)),
           "mean_week_pct": float(wr.mean() * 100), "t_weeks": float(wr.mean() / wr.std(ddof=1) * np.sqrt(len(wr))),
           "total_pct": _cum(wr) * 100, "cagr_pct": float(((1 + _cum(wr)) ** (52.18 / len(wr)) - 1) * 100),
           "max_dd_pct": dd, "worst_week_pct": float(wr.min() * 100), "best_week_pct": float(wr.max() * 100),
           "pf_weeks": float(wr[wr > 0].sum() / -wr[wr < 0].sum()) if (wr < 0).any() else None,
           "win_weeks": float((wr > 0).mean()),
           "half1_pct": _cum(wr[rd < HALF]) * 100, "half2_pct": _cum(wr[rd >= HALF]) * 100,
           "avg_gross": float(run["gross"].mean()), "avg_turnover": float(run["turn"][1:].mean())}
    srt = np.sort(wr)
    out["without_best5w_total_pct"] = _cum(srt[:-5]) * 100
    out["without_best5w_sharpe"] = sharpe_w(srt[:-5])
    # calendar months from daily equity
    ser = pd.Series(e, index=days[s0:])
    prev = ser.shift(1).fillna(1.0)
    mon = (ser / prev).groupby(ser.index.strftime("%Y-%m")).prod() - 1
    out["worst_month_pct"] = float(mon.min() * 100)
    yrs = {}
    for y in sorted(set(rd.year)):
        m = rd.year == y
        yrs[int(y)] = {"weeks": int(m.sum()), "ret_pct": round(_cum(wr[m]) * 100, 2), "sharpe": round(sharpe_w(wr[m]), 2)}
    out["by_year"] = yrs
    if "cp" in run:
        cp, cf, cc = run["cp"], run["cf"], run["cc"]
        net = cp + cf - cc
        out["sum_price_pct"] = float(cp.sum() * 100)
        out["sum_funding_pct"] = float(cf.sum() * 100)
        out["sum_cost_pct"] = float(cc.sum() * 100)
        used = np.where((run["wn"] != 0).any(axis=0))[0]
        out["coins"] = int(len(used))
        kx = max(1, int(np.ceil(0.05 * len(used))))
        top = used[np.argsort(-net[used])[:kx]]
        out["without_best5pct_coins_sum_pct"] = float((net.sum() - net[top].sum()) * 100)
        srt = np.sort(net[used])                               # descriptive companions, not in the gate
        out["net_sum_pct"] = float(net.sum() * 100)
        out["without_best1_coin_sum_pct"] = float((net.sum() - srt[-1]) * 100)
        out["without_best3_coins_sum_pct"] = float((net.sum() - srt[-3:].sum()) * 100)
        out["without_best_and_worst5pct_sum_pct"] = float((net.sum() - srt[-kx:].sum() - srt[:kx].sum()) * 100)
        out["best_coins"] = [[D.syms[c], round(float(net[c] * 100), 2)] for c in top]
        # legs as trades: one row per coin per week held
        wn, wk = run["wn"], run["wk"]
        rows = wn != 0
        lr = wk[rows] / np.abs(wn[rows])
        side = np.sign(wn[rows])
        win, loss = lr[lr > 0], lr[lr <= 0]
        out["legs"] = {"n": int(rows.sum()), "win_rate": float((lr > 0).mean()),
                       "be_win_rate": float(-loss.mean() / (win.mean() - loss.mean())) if len(win) and len(loss) else None,
                       "mean_pct": float(lr.mean() * 100), "avg_win_pct": float(win.mean() * 100) if len(win) else None,
                       # notional-weighted: netted books (P1+P2) hold some tiny legs whose cost/notional is huge
                       "mean_pct_notional_weighted": float(wk[rows].sum() / np.abs(wn[rows]).sum() * 100),
                       "long_mean_pct": float(lr[side > 0].mean() * 100) if (side > 0).any() else None,
                       "short_mean_pct": float(lr[side < 0].mean() * 100) if (side < 0).any() else None,
                       "per_year": float(rows.sum() / (len(wr) / 52.18)),
                       "median_hold_days": median_hold(wn) * 7}
        out["positions_avg"] = float(rows.sum(axis=1).mean())
    return out


def median_hold(wn: np.ndarray) -> float:
    """Median number of consecutive weeks a coin stays on the same side."""
    runs = []
    s = np.sign(wn)
    for c in np.where((s != 0).any(axis=0))[0]:
        prev, n = 0.0, 0
        for x in s[:, c]:
            if x != 0 and x == prev:
                n += 1
            else:
                if n:
                    runs.append(n)
                n = 1 if x != 0 else 0
            prev = x
        if n:
            runs.append(n)
    return float(np.median(runs)) if runs else 0.0


def gate(m1: dict, m2: dict) -> dict:
    return {"sharpe_1x_ge_1": m1["sharpe"] >= 1.0, "sharpe_2x_ge_0.5": m2["sharpe"] >= 0.5,
            "half1_pos": m1["half1_pct"] > 0, "half2_pos": m1["half2_pct"] > 0, "dd_ge_-25": m1["max_dd_pct"] >= -25,
            "without_best5w_pos": m1["without_best5w_total_pct"] > 0,
            "without_best5pct_coins_pos": m1.get("without_best5pct_coins_sum_pct", -1) > 0}


def dump(obj, name: str) -> Path:
    f = OUT / name
    f.write_text(json.dumps(obj, indent=1, default=lambda x: x.tolist() if hasattr(x, "tolist") else str(x)))
    return f
