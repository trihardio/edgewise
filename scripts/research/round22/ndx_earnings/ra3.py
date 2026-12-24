"""Read-across from the first price after the filing: linked names reported last night or this morning; their GAP is known at the open; the names that did not report are bought at that open. Outcome: open to close, then the next sessions. All hedged with beta x QQQ."""
from lab import *
A = np.array(abn()); OC_ = np.array(oc()); GAP = A - OC_; C = np.array(cabn()); mc = np.array(MC); dv = np.array(np.load(D / "dv20.npy", mmap_mode="r")); sd_ = np.array(next(facts())); PI = np.array(np.load(D / "peer_i.npy")); PW = np.array(np.load(D / "peer_w.npy")); ms = np.unique(mon); mi = np.searchsorted(ms, mon)
k = events(); k = k[k.prt & k.when.isin(["A", "B"])]; k["g"] = (GAP[k.rd, k.q] / k.sd.clip(.008)).clip(-10, 10); k["gr"] = GAP[k.rd, k.q]; k = k[np.isfinite(k.g)]; rep_ = np.zeros((T, N), bool); ev = events(); rep_[ev.rd, ev.q] = True; rows = []
for t, g in k.groupby("rd"):
    if t < 130 or t + 6 >= T: continue
    p, w = PI[mi[t]], PW[mi[t]]; x = np.full(N, np.nan, "f4"); x[g.q] = g.g; lm = np.zeros(N, "f4"); lm[g.q] = np.log(g.mc.clip(1e8)); u = np.flatnonzero((p[:, 0] >= 0) & (np.nan_to_num(mc[t - 1]) >= 2e9) & ~rep_[t] & ~(dv[t - 1] < 2e7) & np.isfinite(OC_[t]))
    a = x[p[u]]; v = np.isfinite(a) & (w[u] >= .2); ww = np.where(v, w[u], 0); s = ww.sum(1); h = s > 0; u, ww, a, s, v = u[h], ww[h], a[h], s[h], v[h]
    sg = (ww * np.nan_to_num(a)).sum(1); sd = sd_[t - 1, u].clip(.008); f = lambda n: C[t + 1 + n, u] - C[t + 1, u]
    rows.append(np.column_stack([np.full(len(u), t), u, sg / s, s, ww.max(1), v.sum(1), sg, GAP[t, u] / sd, OC_[t, u], f(1), f(5), sd, (v * lm[p[u]]).max(1), mc[t - 1, u]]).astype("f4"))
r = pd.DataFrame(np.vstack(rows), columns="t q z s wm n sg own oc f1 f5 sd big mc".split()); r["q"] = r.q.astype(int); r["nas"] = nas[r.q]; r["mem"] = mem[r.t.astype(int), r.q]; r["y"] = yr[r.t.astype(int)]; r.to_parquet(D / "ra3.parquet"); print(len(r), "days", r.t.nunique())
def line(lab, v, sig, cuts):
    o = []
    for lo, hi in cuts:
        g = v[(v[sig] > lo) & (v[sig] <= hi)]; a = tstat(g.oc.clip(-.2, .2), g.t); l = g[g.y >= 2020]; b = tstat(l.oc.clip(-.2, .2), l.t); c = tstat(g.f5.clip(-.3, .3), g.t // 5); o.append("[%d, gap %+.1fsd] %+.0f(%.1f) late %+.0f(%.1f) next5 %+.0f(%.1f)" % (len(g), g.own.mean(), 1e4 * a[0], a[1], 1e4 * b[0], b[1], 1e4 * c[0], c[1]))
    print(lab, "|", " | ".join(o), flush=True)
cz = ((-99, -3), (-3, -1.5), (1.5, 3), (3, 99)); cs = ((-99, -2.5), (-2.5, -1.2), (1.2, 2.5), (2.5, 99))
for un, u in (("nas", r.nas), ("nyse", ~r.nas), ("members", r.mem)):
    line(un + " mean gap z", r[u], "z", cz); line(un + " link x gap z", r[u], "sg", cs); line(un + " close link >.45", r[u & (r.wm > .45)], "sg", cs); line(un + " leader > $100bn", r[u & (r.big > np.log(1e11))], "sg", cs)
    line(un + " own gap under half", r[u & (np.sign(r.sg) * r.own < .3)], "sg", cs); line(un + " own gap over 1 sd along", r[u & (np.sign(r.sg) * r.own > 1)], "sg", cs)
