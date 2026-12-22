"""Engine M: MODELLED option prices. Black-76 with IV = Deribit's DVOL index x a smile table measured on 2024-11..2026-12
prints (round 14 W3), measured half-spreads, Deribit fees, daily 08:00 UTC marks, settlement at Deribit's delivery price.
path() gives the daily P&L of one structure as a fraction of spot at entry, costs inside."""
import sys
from functools import lru_cache
from pathlib import Path
import numpy as np, pandas as pd
H = Path(__file__).resolve().parent; W = H.parent.parent / "round14/w3_options"; sys.path.insert(0, str(W))
import sim
from sim import leg_values, _kvec, FEE, CAP, DFEE, DGRID
from common import strike_for_delta, grid_step, delta
PERP = 0.0007   # perp fee + slippage a side
class Coin:
    def __init__(s, c):
        r = lambda k: pd.read_parquet(H / f"data/{k}_{c}.parquet").iloc[:, 0]
        d, p, f = r("delivery"), r("perp"), r("fund8h"); v = r("dvol") if c != "SOL" else p * np.nan
        s.c = c; ix = pd.date_range(pd.Timestamp("2019-04-01 08:00", tz="UTC"), p.index[-1], freq="D"); s.ix = ix
        s.S = d.reindex(ix).fillna(p.reindex(ix)).ffill().to_numpy(); s.dv = v.reindex(ix).ffill(limit=2).to_numpy()
        s.fund = f.rolling("1D").sum().div(8).reindex(ix, method="ffill").fillna(0).to_numpy()          # funding paid over the past day (1h rows of an 8h rate)
        s.basis = (f.rolling("7D").mean() * 3 * 365).reindex(ix, method="ffill").fillna(0).clip(-.3, .6).to_numpy()
        s.cal = sim._cal(c if c != "SOL" else "ETH", "pooled", "-", 0.0, 1.0); s.i = {t: k for k, t in enumerate(ix)}
CO = {}
def coin(c):
    if c not in CO: CO[c] = Coin(c)
    return CO[c]
@lru_cache(maxsize=None)
def path(c, i, tenor, legs, hold=None, hedge=False, hm=1.0, fm=1.0, ivm=1.0):
    """legs: ((is_call, |delta| target, qty), ...). Returns np array: pnl on each of the `hold` days after day i, / S[i]; None if data lacks."""
    C = coin(c); hold = tenor if hold is None else hold
    if i + hold >= len(C.S) or not np.isfinite(C.dv[i:i + hold + 1]).all(): return None
    S0 = C.S[i]; F0 = S0 * np.exp(C.basis[i] * tenor / 365); step = grid_step(c, S0); K = []
    for cl, d, q in legs:
        s = C.dv[i] * ivm / 100 * np.interp(d, DGRID, _kvec(C.cal.kcall if cl else C.cal.kput, np.array([float(tenor)]))[0])
        K.append(round(strike_for_delta(F0, tenor / 365, s, d, cl) / step) * step)
    K = np.array(K); cl = np.array([l[0] for l in legs]); q = np.array([l[2] for l in legs], float)
    n = hold + 1; tau = (tenor - np.arange(n)).astype(float); S = C.S[i:i + n]; F = S * np.exp(C.basis[i:i + n] * tau / 365); dv = C.dv[i:i + n] * ivm
    p, ca, hf = leg_values(K[None], F[:, None], S[:, None], tau[:, None], dv[:, None], C.cal)
    V = np.where(cl, ca, p)
    if hold == tenor: V[-1] = np.where(cl, np.maximum(S[-1] - K, 0), np.maximum(K - S[-1], 0)); hf[-1] = 0
    fee = lambda j, r: np.minimum(r * S[j], CAP * V[j]) * fm
    val = V @ q; pnl = np.diff(val); pnl[0] -= np.abs(q) @ (np.minimum(hf[0], V[0]) * hm + fee(0, FEE))
    pnl[-1] -= np.abs(q) @ (np.minimum(hf[-1], V[-1]) * hm + fee(-1, DFEE if hold == tenor else FEE))
    if hedge:
        sg, _ = sim.sigma(K[None], F[:-1, None], tau[:-1, None], dv[:-1, None], C.cal); D = delta(F[:-1, None], K[None], tau[:-1, None] / 365, sg, cl) @ q
        pnl += -D * np.diff(S) + D * S[:-1] * C.fund[i + 1:i + n]          # short perp receives positive funding
        tr = np.abs(np.diff(np.r_[0, D, 0])) * S * PERP * fm; pnl[0] -= tr[0]; pnl -= tr[1:]
    return pnl / S0
STR = {  # structures per 1 unit of underlying
 "C50": ((True, .5, 1),), "C25": ((True, .25, 1),), "C10": ((True, .1, 1),), "CS50/20": ((True, .5, 1), (True, .2, -1)), "CS30/10": ((True, .3, 1), (True, .1, -1)),
 "P50": ((False, .5, 1),), "P25": ((False, .25, 1),), "P10": ((False, .1, 1),), "PS50/20": ((False, .5, 1), (False, .2, -1)), "-P50": ((False, .5, -1),), "-P25": ((False, .25, -1),), "-PS30/10": ((False, .3, -1), (False, .1, 1)),
 "-C25": ((True, .25, -1),), "-CS30/10": ((True, .3, -1), (True, .1, 1)), "RR25": ((True, .25, 1), (False, .25, -1)), "STD": ((True, .5, 1), (False, .5, 1)), "STG25": ((True, .25, 1), (False, .25, 1)),
 "-STD": ((True, .5, -1), (False, .5, -1)), "IC30/10": ((True, .3, -1), (False, .3, -1), (True, .1, 1), (False, .1, 1)), "IB50/10": ((True, .5, -1), (False, .5, -1), (True, .1, 1), (False, .1, 1)),
 "RATIO": ((True, .4, 1), (True, .15, -2)), "BWB": ((True, .4, -1), (True, .15, 2))}
if __name__ == "__main__":
    for c in ("BTC", "ETH"):
        C = coin(c); i = C.i[pd.Timestamp("2024-06-07 08:00", tz="UTC")]
        x = path(c, i, 7, STR["IC30/10"]); t = sim.trade_m(c, C.ix[i], "IC", .3, .1, 7, "hold"); print(c, x.round(4), {k: (round(v, 4) if isinstance(v, float) else v) for k, v in t.items() if k in ("pnl", "r", "credit", "spot", "R", "one_r", "net")}, list(t)[:30])
