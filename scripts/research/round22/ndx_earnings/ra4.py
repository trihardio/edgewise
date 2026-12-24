"""Where the read-across at the open lives. Reads ra3.parquet plus who reported when; hedged open to close in bps before costs."""
from lab import *
r = pd.read_parquet(D / "ra3.parquet"); r["t"] = r.t.astype("i4"); k = events(); k = k[k.prt & k.when.isin(["A", "B"])]
PI = np.array(np.load(D / "peer_i.npy")); PW = np.array(np.load(D / "peer_w.npy")); ms = np.unique(mon); mi = np.searchsorted(ms, mon); A = np.array(abn()); OC_ = np.array(oc()); GAP = A - OC_
k["g"] = (GAP[k.rd, k.q] / k.sd.clip(.008)).clip(-10, 10); k = k[np.isfinite(k.g)]; G = np.full((T, N), np.nan, "f4"); G[k.rd, k.q] = k.g; B = np.zeros((T, N), bool); B[k.rd[k.when == "B"], k.q[k.when == "B"]] = True; L = np.zeros((T, N), "f4"); L[k.rd, k.q] = k.x0 - GAP[k.rd, k.q]     # the reporter's own open to close
t, q = r.t.values, r.q.values; p = PI[mi[t], q]; w = PW[mi[t], q]; tt = t[:, None]; a = G[tt, p]; v = np.isfinite(a) & (w >= .2); ww = np.where(v, w, 0) * np.nan_to_num(a); b = B[tt, p]
r["sB"] = np.where(b, ww, 0).sum(1); r["sA"] = np.where(~b, ww, 0).sum(1); aw = np.abs(ww); r["top"] = aw.max(1) / (aw.sum(1) + 1e-9); j = aw.argmax(1); i_ = np.arange(len(r)); r["lead"] = p[i_, j]; r["lg"] = a[i_, j]; r["lw"] = w[i_, j]; r["loc"] = L[t, r.lead.values]; r["raw"] = 1 / np.array(O)[t, q] - 1; r["dv"] = np.array(np.load(D / "dv20.npy", mmap_mode="r"))[t - 1, q]
r["same"] = sic[q] // 100 == sic[r.lead.values] // 100; r.to_parquet(D / "ra4.parquet"); x = np.sign(r.sg) * r.oc; S = r.sg.abs() > 2.5
def ln(lab, m):
    o = []
    for s, d in ((1, "long"), (-1, "short")):
        g = r[m & (np.sign(r.sg) == s)]; c = tstat(s * g.oc.clip(-.2, .2), g.t); y = s * g.oc; dm = y.groupby(g.t).mean(); o.append("%s n %5d days %4d %+.0f (%.1f) med %+.0f win %.0f%% day-mean %+.0f(%.1f) sd %.1f%%" % (d, len(g), g.t.nunique(), 1e4 * c[0], c[1], 1e4 * y.median(), 100 * (y > 0).mean(), 1e4 * dm.mean(), dm.mean() / dm.std() * np.sqrt(len(dm)), 100 * y.std()))
    print(f"{lab:34s}", " | ".join(o), flush=True)
ln("all 2bn+, |sg|>2.5", S); ln("|sg|>4", r.sg.abs() > 4); ln("|sg| 1.5-2.5", r.sg.abs().between(1.5, 2.5))
ln("all before the open", S & (np.sign(r.sB) == np.sign(r.sg)) & (r.sA.abs() < .3)); ln("all the evening before", S & (np.sign(r.sA) == np.sign(r.sg)) & (r.sB.abs() < .3)); ln("both agree", S & (r.sA * r.sB > .5))
ln("one leader makes 80%+", S & (r.top > .8)); ln("several", S & (r.top < .5)); ln("same industry", S & r.same); ln("other industry", S & ~r.same)
for lo, hi in ((2e9, 5e9), (5e9, 2e10), (2e10, 1e11), (1e11, 1e14)): ln("size %.0f-%.0fbn" % (lo / 1e9, hi / 1e9), S & r.mc.between(lo, hi))
for lo, hi in ((2e7, 5e7), (5e7, 2e8), (2e8, 1e12)): ln("volume $%.0f-%.0fm" % (lo / 1e6, hi / 1e6), S & r.dv.between(lo, hi))
for a_, b_ in ((-9, -.3), (-.3, .3), (.3, 1), (1, 9)): ln(f"own gap along {a_}..{b_} sd", S & (np.sign(r.sg) * r.own).between(a_, b_))
print("by year, day means of |sg|>2.5, long / short bps:", " ".join(f"{y % 100}:{1e4 * (g[g.sg > 0].groupby('t').oc.mean().mean()):+.0f}/{-1e4 * (g[g.sg < 0].groupby('t').oc.mean().mean()):+.0f}" for y, g in r[S].groupby("y")))
print("unhedged long", 1e4 * r[S & (r.sg > 0)].raw.mean(), "short", -1e4 * r[S & (r.sg < 0)].raw.mean()); g = r[S]; print("leader's own open to close, same sign:", 1e4 * (np.sign(g.sg) * g["loc"]).mean())
