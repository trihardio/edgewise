"""Month by month: all companies of a size band, split by whether a warning filing came in the last 126 sessions. Which warnings count is decided each January from earlier events only (scan table rebuilt per year)."""
from lib22 import *
e = pd.read_parquet(W / "ev_small.parquet", columns=["j", "k", "p", "mc", "g63", "y"]); fl = pd.read_parquet(W / "flags.parquet"); fl = fl[~fl.t.str.startswith("p_")]   # forms and items only: live from data.sec.gov
ev = []
for t, q in fl.groupby("t"): ev.append(fresh(q, 63))
ev = pd.concat(ev).merge(e, on=["j", "k"]); ev = ev[(ev.p >= 1) & (ev.mc >= 5e7)]
def rules(Y, lim=-.03, tt=-2.5):
    s = np.searchsorted(yr, Y); h = ev[ev.k + 64 < s]; o = {}
    for t, q in h.groupby("t"):
        mu, z, n = cm(q.g63, q.k)
        if n >= 100 and mu < lim and z < tt: o[t] = mu
    return o
ME_ = np.flatnonzero(np.r_[ym[1:] != ym[:-1], True])[:-1]; ME_ = ME_[(yr[ME_] >= 2013) & (ME_ + 24 < T)]; Pm = {m: None for m in ME_}
c1 = np.array([1, 2]); LC = np.log1p(etf("IWM")); CIW = np.r_[0, np.cumsum(LC)]; bands = {"50-300m": (5e7, 3e8), "300m-2bn": (3e8, 2e9)}; rows = []; R_ = {}; cur = None
for a, m in enumerate(ME_):
    y = yr[min(m + 1, T - 1)]
    if cur != y: rl = rules(y); cur = y; bad = fl[fl.t.isin(rl)]; bj, bk = bad.j.values, bad.k.values; print(y, len(rl), " ".join(sorted(rl)), flush=True)
    nx = ME_[a + 1] if a + 1 < len(ME_) else min(m + 21, T - 2); p = np.array(P[m, :]); mc = np.array(MC[m, :]); r = np.expm1(np.array(CL[nx + 2, :], "f8") - np.array(CL[m + 2, :], "f8")); r = np.where(LAST >= m + 1, r, np.nan)
    f = np.zeros(N, bool); w = (bk <= m + 1) & (bk > m - 126); f[bj[w]] = True; iw = np.expm1(CIW[nx + 2] - CIW[m + 2])
    for b, (lo, hi) in bands.items():
        u = (p >= 2) & (mc >= lo) & (mc < hi) & np.isfinite(r); rows.append((b, days[m], u.sum(), f[u].mean(), np.clip(r[u & ~f], -1, 3).mean(), np.clip(r[u & f], -1, 3).mean(), iw))
o = pd.DataFrame(rows, columns=["b", "d", "n", "share", "clean", "bad", "iwm"]); o.to_parquet(W / "mon1.parquet")
for b, q in o.groupby("b"):
    g = q.groupby(pd.DatetimeIndex(q.d).year); print(b, "n", int(q.n.mean()), "flagged", q.share.mean().round(2), "a year: clean %.1f bad %.1f iwm %.1f" % tuple(1200 * q[c].mean() for c in ("clean", "bad", "iwm")), "clean-iwm t %.1f" % ((q.clean - q.iwm).mean() / (q.clean - q.iwm).std() * len(q) ** .5), "clean-bad t %.1f" % ((q.clean - q.bad).mean() / (q.clean - q.bad).std() * len(q) ** .5))
    print("  clean-iwm by year", (100 * g.apply(lambda x: (x.clean - x.iwm).sum())).round(0).astype(int).to_dict()); print("  clean-bad by year", (100 * g.apply(lambda x: (x.clean - x.bad).sum())).round(0).astype(int).to_dict())
