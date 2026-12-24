"""Reviewer's plain-rule book on real minutes; helper for later scripts"""
import numpy as np, pandas as pd
from pathlib import Path
W = Path(__file__).parent / "data"; days = np.load(W / "base.npz")["days"]
RM = {1, 2, 4, 5, 7, 8, 10, 11}; month = days.astype("datetime64[M]").astype(int) % 12 + 1; year = days.astype("datetime64[Y]").astype(int) + 1970
def load(f="sig3"): return pd.read_parquet(W / f"{f}.parquet")
def tradable(S, lo=5e6, hi=5e7): return S[(S.mc >= 7e8) & (S.pp >= 3) & (S.dv >= lo) & (S.dv < hi)]
def trades(S, col="pm", bar=2.5, entry="o1", exit="P", clean=True):
    s = S[(S[col].abs() > bar) & (S.n > 0)].copy(); s["d"] = np.sign(s[col]); s = s[~((s.d < 0) & (s.ry <= -.10))]
    ex = s.pc * (1 + 0) if False else s[exit]; s["g"] = ex / s[entry] - 1; s["gq"] = (s.qp1600 if exit in ("P", "p1600") else s["q" + exit]) / s["q" + entry] - 1
    if clean: s = s[(s.g.abs() < .6) & ((s.o1 / (s.P * s.O) - 1).abs() < .25)]
    return s.dropna(subset=["g"])
def book(s, cost=5e-4, cap=.10, sess=None, qcost=5e-4):
    """equal money, min(cap, 1/n), net beta hedged with QQQ"""
    n = s.groupby("t").g.transform("size"); w = np.minimum(cap, 1 / n) * s.d; r = (w * s.g - w.abs() * 2 * cost).groupby(s.t).sum(); nb = (w * s.beta).groupby(s.t).sum(); q = s.groupby("t").gq.first()
    r = r - nb * q - nb.abs() * 2 * qcost; out = pd.Series(0., index=sess if sess is not None else r.index); out[r.index] = r.values; return out
def sessions(S, a=2014): return np.array([t for t in np.sort(S.t[S.have].unique())])
def allsess(y0, y1=2026, last=None):
    k = np.flatnonzero((year >= y0) & (year <= y1)); return k[k <= last] if last is not None else k
def stats(r):
    v = np.asarray(r); eq = np.cumprod(1 + v); a = v[v != 0]; return dict(cagr=round(100 * (eq[-1] ** (252 / len(v)) - 1), 1), sharpe=round(v.mean() / v.std() * 252 ** .5, 2), dd=round(100 * (1 - eq / np.maximum.accumulate(np.r_[1, eq])[1:]).max(), 1), act=len(a), t=round(a.mean() / a.std() * len(a) ** .5, 1), green=round(100 * (a > 0).mean(), 1))
def years(r): return {int(y): round(100 * (np.prod(1 + g.values) - 1), 1) for y, g in r.groupby(year[r.index])}
if __name__ == "__main__":
    S = load(); S = S[S.have & np.isin(month[S.t], list(RM))]; last = np.flatnonzero(days <= np.datetime64("2026-02-28"))[-1]; S = S[S.t <= last]; print("sessions with minutes in report months", S.t.nunique(), "months", len(np.unique(days[S.t].astype("datetime64[M]"))))
    u = tradable(S); al = allsess(2014, last=last)
    for hi in (5e7, 1e8):
        for bar in (1.5, 2, 2.5, 3):
            s = trades(tradable(S, hi=hi), bar=bar); s = s[s.t >= al[0]]; r = book(s, sess=al); h = s.d * (s.g - s.beta * s.gq); print(int(hi / 1e6), bar, len(s), "bps", round(1e4 * h.mean(), 1), stats(r), "since 2018", stats(r[year[r.index] >= 2018]))
    s = trades(tradable(S), bar=2.5); s = s[s.t >= al[0]]; r = book(s, sess=al); print(years(r)); print("no bar in the first minute:", (s.ko > 570).mean(), "entry missing", tradable(S)[(tradable(S).pm.abs() > 2.5)].o1.isna().mean())
    for e in ("o1", "p931", "p935", "p1000"):
        for x in ("P", "p1600", "p1559"): s2 = trades(tradable(S), entry=e, exit=x); s2 = s2[s2.t >= al[0]]; h = s2.d * (s2.g - s2.beta * s2.gq); print(e, x, len(s2), "hedged bps", round(1e4 * h.mean(), 1), stats(book(s2, sess=al)))
    s["h"] = s.d * (s.g - s.beta * s.gq); print(s.groupby("yr").h.agg(["size", "mean"]).round(4).T.to_string())
    for nm, m in dict(long=s.d > 0, short=s.d < 0, nasdaq=s.nas, nyse=~s.nas, dead=s.dead, recent_own=s.since < 20).items(): print(nm, int(m.sum()), round(1e4 * s.h[m].mean(), 1), stats(book(s[m], sess=al)))
