"""The read-across with a signal that exists before the auction: leaders' pre-market price (last trade by 09:24) against yesterday's close; orders for the 09:30 auction. Fill bounds: first print of the bar (best case), middle of the first minute, 09:31. Also: buy the peer already before the open."""
from lab import *
import glob
fs = sorted(glob.glob(str(D / "min/*.parquet"))); C1 = []
for f in fs:
    m = pd.read_parquet(f); m["s"] = m.s.str.replace(".", "-", regex=False); m = m.sort_values(["d", "s", "k"]).drop_duplicates(["d", "s", "k"]); g = m[(m.k >= 570) & (m.k <= 590)]; pm = m[(m.k <= 564) & (m.volume > 0)]
    x = pd.DataFrame({"o30": g[g.k == 570].groupby(["d", "s"]).open.first(), "c30": g[g.k == 570].groupby(["d", "s"]).close.first(), "o31": g[g.k.between(571, 575)].groupby(["d", "s"]).open.first(), "o35": g[g.k.between(575, 579)].groupby(["d", "s"]).open.first(), "cl": m[m.k.between(950, 959)].groupby(["d", "s"]).close.last(), "pm": pm.groupby(["d", "s"]).close.last(), "pk": pm.groupby(["d", "s"]).k.last(), "pv": pm.assign(u=pm.close * pm.volume).groupby(["d", "s"]).u.sum()}).reset_index(); C1.append(x)
x = pd.concat(C1); dm = {str(d): i for i, d in enumerate(days)}; sm = {s: i for i, s in enumerate(ys)}; x["t"] = x.d.map(dm); Q = x[x.s == "QQQ"].set_index("t"); x["q"] = x.s.map(sm); x = x[x.q.notna()].copy(); x["q"] = x.q.astype(int); t, q = x.t.values, x.q.values; BE = np.load(D / "beta.npy", mmap_mode="r"); be = np.nan_to_num(np.array(BE)[t - 1, q], nan=1.); x["be"] = be; Rr = np.array(R); OO = np.array(O)
x["ok"] = (np.abs(x.o30 / x.cl / OO[t, q] - 1) < .01) & np.isfinite(Rr[t, q]); x["pc"] = x.cl / (1 + Rr[t, q]); qpc = Q.cl / (1 + pd.Series(qqq, dtype=float).reindex(Q.index).values); x["qg"] = (Q.pm / qpc - 1).reindex(t).values; x["gpm"] = x.pm / x.pc - 1 - be * x.qg
for c, a in (("rA", "o30"), ("rB", None), ("rC", "o31"), ("rD", "o35"), ("rP", "pm")): p = x[a] if a else (x.o30 + x.c30) / 2; qp = Q[a] if a else (Q.o30 + Q.c30) / 2; x[c] = x.cl / p - 1 - be * (Q.cl / qp - 1).reindex(t).values
x["pre2open"] = x.o30 / x.pm - 1 - be * (Q.o30 / Q.pm - 1).reindex(t).values
k = events(); k = k[k.prt & k.when.isin(["A", "B"])][["rd", "q", "sd"]].rename(columns={"rd": "t"}); z_ = k.merge(x[x.ok][["t", "q", "gpm", "pv"]], on=["t", "q"]); have = np.full((T, N), np.nan, "f4"); have[z_.t, z_.q] = np.where(z_.pv >= 2e4, (z_.gpm / z_.sd.clip(.008)).clip(-10, 10), np.nan); print("months", len(fs), "reporters with a pre-market price", round(np.isfinite(have[z_.t, z_.q]).mean(), 2))
r = pd.read_parquet(D / "ra4.parquet", columns=["t", "q", "sg", "oc", "mc", "dv", "y", "own", "sd"]); PI = np.array(np.load(D / "peer_i.npy")); PW = np.array(np.load(D / "peer_w.npy")); ms = np.unique(mon); mi = np.searchsorted(ms, mon); v = r.merge(x[x.ok], on=["t", "q"]); p, w = PI[mi[v.t], v.q], PW[mi[v.t], v.q]; a = have[v.t.values[:, None], p]; h = np.isfinite(a) & (w >= .2); v["sp"] = (np.where(h, w, 0) * np.nan_to_num(a)).sum(1); v.to_parquet(D / "min2.parquet"); print("rows", len(v), "corr of the two signals %.2f" % np.corrcoef(v.sg, v.sp)[0, 1])
def tab(lab, m_, s):
    g = v[m_]; ss = np.sign(g[s]); o = []
    for c in ("rA", "rB", "rC", "rD", "rP", "pre2open"): e = np.isfinite(g[c]) & (g[c].abs() < .4); b = tstat((ss * g[c])[e].clip(-.2, .2), g.t[e]); o.append("%s %+.0f(%.1f)" % (c, 1e4 * b[0], b[1]))
    print(f"{lab:36s} n {len(g):5d} d {g.t.nunique():4d}", " ".join(o), flush=True)
print("rA first print, rB middle of the first minute, rC 09:31, rD 09:35, rP bought at the last pre-market trade, pre2open that trade to the first print")
sm_ = v.dv < 1e8
for s, nm in (("sg", "leaders' open"), ("sp", "leaders' pre-market")):
    for th in (2, 2.5, 3.5):
        A_ = v[s].abs() > th; tab(f"{nm} > {th}", A_, s); tab(f"{nm} > {th} long", v[s] > th, s); tab(f"{nm} > {th} under $100m a day", A_ & sm_, s); tab(f"{nm} > {th} under $20bn", A_ & (v.mc < 2e10), s)
