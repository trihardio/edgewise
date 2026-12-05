"""S1 pairs (Gatev-style formation/trading, Engle-Granger selection, OU half-life), Binance USDT-M perps, daily bars.

Fixed before the run (2026-12-05, task brief + the choices the brief left open, written here first):
- Formation days F = 2020-01-01 + 30k days. Universe at F: perps with a close on each of the 180 days F-180..F-1, ranked
  by quote volume over F-30..F-1, top 30 (fewer when fewer qualify).
- Every unordered pair: Engle-Granger on log closes over F-180..F-1 (house edgewise.quant.diagnostics.engle_granger:
  statsmodels coint, constant, ADF lags by AIC, OLS hedge ratio, both directions); the direction with the lower p is
  the pair's. Keep pairs with hedge ratio beta > 0 (a long/short pair), p < 0.05 and AR(1) half-life (house half_life)
  in [1, 20] days; the 10 lowest p trade.
- Spread = log A - beta log B; z = (spread - formation mean) / formation sd (ddof 1). Signals on daily closes F..F+29,
  fills at the next open. Enter when 2 <= |z| < 4 on closes F..F+28: z <= -2 long A / short B, z >= 2 the reverse.
  Weights: A gets 1/(1+beta), B beta/(1+beta) of the pair's gross; every pair 10% of capital gross.
- Exit at the next open after the first close with: |z| >= 4 (stop), z crossing 0 (mean), sessions held >= 2 x
  half-life (time; session 1 = the entry day's close), or the period's last close F+29 (period). A leg whose data end
  (delisted) closes the pair at its last close (stale). After a mean exit the pair may enter again in the period;
  after a stop or time exit it is done for the period.
- Costs and funding: lib.trade_pnl on every leg. Design trades = entry fill before 2024-07-01; open trades at the cut
  are closed at the 2024-06-30 close (flagged stale).
- Control: each real trade's entry and exit days with a random beta > 0 pair of the same formation (all 435 pairs
  eligible, selected ones included), side from that pair's own z at the signal close (z < 0 long the spread); 200
  draws, seed 7. Percentile of the real mean net return per trade (pass metric) and of the real daily Sharpe.

  .venv/bin/python -I scripts/research/round9/crypto-statarb/s1_pairs.py
"""

from __future__ import annotations

import json
import multiprocessing as mp
import pickle
import sys
from itertools import combinations
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib  # noqa: E402

from edgewise.quant.diagnostics import engle_granger, half_life  # noqa: E402

FORM, TOPN, NPAIRS, PERIOD, GROSS = 180, 30, 10, 30, 0.10
_P: lib.Panel | None = None


def universe(P: lib.Panel, F: int) -> list[int]:
    ok = ~np.isnan(P.C[F - FORM:F]).any(axis=0)
    vol = P.QV[F - 30:F].sum(axis=0)
    ok &= vol > 0
    idx = np.nonzero(ok)[0]
    return [int(i) for i in idx[np.argsort(-vol[idx], kind="stable")][:TOPN]]


def form_one(F: int, P: lib.Panel | None = None) -> dict:
    P = P or _P
    U = universe(P, F)
    L = np.log(P.C[F - FORM:F])
    pairs = []
    for i, j in combinations(U, 2):
        eg = engle_granger(L[:, i], L[:, j])
        d = min(("y_on_x", "x_on_y"), key=lambda k: eg[k]["p"])
        a, b = (i, j) if d == "y_on_x" else (j, i)
        r = eg[d]
        if r["beta"] <= 0:
            continue
        s = L[:, a] - r["beta"] * L[:, b]
        pairs.append({"a": a, "b": b, "beta": r["beta"], "p": r["p"], "hl": half_life(s),
                      "mu": float(s.mean()), "sd": float(s.std(ddof=1))})
    sel = sorted([q for q in pairs if q["p"] < 0.05 and q["hl"] is not None and 1 <= q["hl"] <= 20],
                 key=lambda q: q["p"])[:NPAIRS]
    return {"F": F, "U": U, "pairs": pairs, "sel": sel}


def _init(tag: str, end: str) -> None:
    global _P
    _P = lib.Panel(pd.Timestamp(end), tag)


def formations(P: lib.Panel, tag: str, end: pd.Timestamp, lo: int = 0) -> list[dict]:
    """Formations whose trading period reaches day lo (0 = all)."""
    f = lib.OUT / f"s1_formations_{tag}.pkl"
    if f.exists():
        return pickle.loads(f.read_bytes())
    Fs = [F for F in range(0, P.N, PERIOD) if F >= FORM and F + PERIOD > lo]
    with mp.Pool(8, initializer=_init, initargs=(tag, str(end))) as pool:
        out = pool.map(form_one, Fs)
    f.write_bytes(pickle.dumps(out))
    return out


def zs(P: lib.Panel, q: dict, t: int, leak: int = 0) -> float:
    """z at the close of day t (leak > 0 reads a later close: the planted leak of check_causal.py only)."""
    t = min(t + leak, P.N - 1)
    return (np.log(P.C[t, q["a"]]) - q["beta"] * np.log(P.C[t, q["b"]]) - q["mu"]) / q["sd"]


def legs(q: dict, side: int) -> list[tuple[int, float]]:
    return [(q["a"], side * GROSS / (1 + q["beta"])), (q["b"], -side * GROSS * q["beta"] / (1 + q["beta"]))]


def simulate(P: lib.Panel, forms: list[dict], leak: int = 0) -> list[dict]:
    """Decisions only (entry/exit days); P&L is computed by lib.trade_pnl afterwards."""
    trades = []
    for fm in forms:
        F = fm["F"]
        last_close = F + PERIOD - 1
        for q in fm["sel"]:
            state, allowed, t = 0, True, F
            while t <= min(last_close, P.N - 1):
                z = zs(P, q, t, leak)
                if state == 0:
                    if (allowed and t < last_close and np.isfinite(z) and 2 <= abs(z) < 4 and t + 1 < P.N
                            and np.isfinite(P.O[t + 1, [q["a"], q["b"]]]).all()):
                        state, e, side, z0 = 1, t + 1, (1 if z < 0 else -1), z
                    t += 1
                    continue
                reason = None
                dead = min(P.last[q["a"]], P.last[q["b"]])
                if dead < t:
                    reason, x = "delist", dead + 1
                elif np.isfinite(z) and abs(z) >= 4:
                    reason = "stop"
                elif np.isfinite(z) and side * z >= 0:
                    reason = "mean"
                elif t - e + 1 >= 2 * q["hl"]:
                    reason = "time"
                elif t == last_close:
                    reason = "period"
                if reason:
                    x = x if reason == "delist" else t + 1
                    trades.append({"F": F, "a": q["a"], "b": q["b"], "beta": q["beta"], "hl": q["hl"], "p": q["p"],
                                   "side": side, "z0": z0, "t": e - 1, "e": e, "x": x, "ts": t, "reason": reason})
                    state = 0
                    allowed = reason == "mean"
                t += 1
            if state:  # still open at the end of the data (the cut): closed at the last close by trade_pnl
                trades.append({"F": F, "a": q["a"], "b": q["b"], "beta": q["beta"], "hl": q["hl"], "p": q["p"],
                               "side": side, "z0": z0, "t": e - 1, "e": e, "x": P.N, "ts": P.N,
                               "reason": "cut"})
    return trades


def price(P: lib.Panel, trades: list[dict], k: float, lo: int = 0, hi: int | None = None):
    """Trades with entry day in [lo, hi): P&L table and the book's daily P&L."""
    hi = P.N if hi is None else hi
    daily = np.zeros(P.N)
    rows = []
    for tr in trades:
        if not lo <= tr["e"] < hi:
            continue
        g, c, f, st = lib.trade_pnl(P, legs(tr, tr["side"]), tr["e"], tr["x"], k, daily)
        rows.append({**tr, "g": GROSS, "gross": g, "cost": c, "fund": f, "net": g - c + f, "stale": st})
    return pd.DataFrame(rows), daily


def control(P: lib.Panel, forms: list[dict], trades: list[dict], start: int, draws: int = 200, seed: int = 7,
            lo: int = 0, hi: int | None = None) -> tuple[np.ndarray, np.ndarray]:
    hi = P.N if hi is None else hi
    rng = np.random.default_rng(seed)
    byF = {fm["F"]: fm["pairs"] for fm in forms}
    real = [tr for tr in trades if lo <= tr["e"] < hi]
    means, shs = np.empty(draws), np.empty(draws)
    for dnum in range(draws):
        daily = np.zeros(P.N)
        nets = []
        for tr in real:
            pool = byF[tr["F"]]
            for _ in range(1000):
                q = pool[rng.integers(len(pool))]
                z = zs(P, q, tr["t"])
                if np.isfinite(z) and z != 0 and np.isfinite(P.O[tr["e"], [q["a"], q["b"]]]).all():
                    break
            side = 1 if z < 0 else -1
            g, c, f, _ = lib.trade_pnl(P, legs(q, side), tr["e"], tr["x"], 1.0, daily)
            nets.append((g - c + f) / GROSS)
        means[dnum] = np.mean(nets)
        shs[dnum] = lib.sharpe(daily[start:hi])
    return means, shs


def run(tag: str = "design", end: pd.Timestamp = lib.CUT, lo_ts: pd.Timestamp | None = None) -> dict:
    P = lib.Panel(end, tag)
    lo = 0 if lo_ts is None else int(P.days.searchsorted(lo_ts))
    forms = formations(P, tag, end, lo)
    trades = simulate(P, forms)
    hi = P.N if tag != "design" else int(P.days.searchsorted(lib.CUT))
    start = FORM if lo == 0 else lo
    res = {"formations": len(forms), "periods_with_pairs": sum(1 for f in forms if f["sel"]),
           "mean_universe": float(np.mean([len(f["U"]) for f in forms]))}
    for k in (1.0, 2.0):
        T, daily = price(P, trades, k, lo, hi)
        res[f"{k:g}x"] = lib.summarize(T, daily, P.days, start, hi)
        if k == 1.0:
            res["1x"]["exit_reasons"] = T["reason"].value_counts().to_dict() if len(T) else {}
            res["1x"]["pairs_distinct"] = int(T[["a", "b"]].drop_duplicates().shape[0]) if len(T) else 0
            res["1x"]["funding_gap_leg_days"] = int(sum(
                (np.isnan(P.F[tr["e"]:min(tr["x"], P.N), c]) & ~np.isnan(P.C[tr["e"]:min(tr["x"], P.N), c])).sum()
                for tr in T.to_dict("records") for c in (tr["a"], tr["b"])))
            T.assign(sym_a=[P.syms[a] for a in T["a"]], sym_b=[P.syms[b] for b in T["b"]],
                     entry=P.days[T["e"]].date).to_csv(lib.OUT / f"s1_trades_{tag}.csv", index=False)
    m, s = control(P, forms, trades, start, lo=lo, hi=hi)
    res["control"] = {"draws": 200, "seed": 7, "mean_net_bps_median": float(np.median(m) * 1e4),
                      "mean_net_bps_p95": float(np.percentile(m, 95) * 1e4),
                      "sharpe_median": float(np.median(s)), "sharpe_p95": float(np.percentile(s, 95)),
                      "real_pct_mean": float((m < res["1x"]["mean_net_bps"] / 1e4).mean() * 100),
                      "real_pct_sharpe": float((s < res["1x"]["sharpe"]).mean() * 100)}
    return res


if __name__ == "__main__":
    out = run()
    (lib.OUT / "s1_design.json").write_text(json.dumps(out, indent=1, default=str))
    o = out["1x"]
    print(json.dumps({k: o.get(k) for k in ("trades", "entry_days", "win_rate", "mean_net_bps", "sharpe", "max_dd_pct")}))
    print("2x", json.dumps({k: out["2x"].get(k) for k in ("mean_net_bps", "sharpe")}), "control", json.dumps(out["control"]))
