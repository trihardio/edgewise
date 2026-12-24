"""Reversal without news: a stock's hedged move of the last 5 sessions less that of the 25 names it moves with; split by whether it reported itself, whether linked names reported, or nobody did. Entry at the next open, 5 sessions."""
from lab import *
A = np.array(abn()); C = np.array(cabn()); OC_ = np.array(oc()); mc = np.array(MC); dv = np.load(D / "dv20.npy", mmap_mode="r"); PI = np.array(np.load(D / "peer_i.npy")); PW = np.array(np.load(D / "peer_w.npy")); ms = np.unique(mon); mi = np.searchsorted(ms, mon); sd_ = np.array(next(facts()))
k = events(); E = np.zeros((T + 1, N), "f4"); np.add.at(E, (k.rd.values + 1, k.q.values), 1); E = np.cumsum(E, 0); rows = []
for t in range(300, T - 7, 1):
    p, w = PI[mi[t]], np.maximum(PW[mi[t]], 0); u = np.flatnonzero((p[:, 0] >= 0) & (np.nan_to_num(mc[t]) >= 2e9) & (np.arange(N) * 0 + t + 6 <= last) & ~(np.array(dv[t]) < 2e7))
    r5 = C[t + 1] - C[t - 4]; pr5 = (r5[p[u]] * w[u]).sum(1) / (w[u].sum(1) + 1e-6); own = E[t + 1, u] - E[t - 4, u]; pe = ((E[t + 1] - E[t - 4])[p[u]] * w[u]).sum(1) / (w[u].sum(1) + 1e-6); on = np.nan_to_num(A[t + 1, u] - OC_[t + 1, u]); f = lambda h: C[t + 1 + h, u] - C[t + 1, u] - on
    s = sd_[t, u].clip(.008) * 2.24; g = (r5[u] - pr5) / s; rows.append(np.column_stack([np.full(len(u), t), u, g, r5[u] / s, pr5 / s, own, pe, f(1), f(5), on]).astype("f4"))
r = pd.DataFrame(np.vstack(rows), columns="t q gap own5 peer5 rep prep f1 f5 on".split()); r["nas"] = nas[r.q.astype(int)]; r["y"] = yr[r.t.astype(int)]; print(len(r))
for un, u in (("nas", r.nas), ("nyse", ~r.nas)):
    for lab, m in (("nobody reported", (r.rep == 0) & (r.prep < .1)), ("linked reported, not own", (r.rep == 0) & (r.prep >= .25)), ("own report", r.rep > 0)):
        v = r[u & m]
        for s in ("gap", "own5"):
            o = []
            for lo, hi in ((-99, -2), (-2, -1), (-1, 1), (1, 2), (2, 99)):
                g = v[(v[s] > lo) & (v[s] <= hi)]
                for e, x in (("", g), ("L", g[g.y >= 2020])): a = tstat(x.f5.clip(-.4, .4), x.t // 5); o.append("%+.2f(%.1f)" % (100 * a[0], a[1]))
            print(f"{un} {lab:26s} {s:5s} n {len(v):7d} f5 by size of move, all then 2020+:", " ".join(o), flush=True)
