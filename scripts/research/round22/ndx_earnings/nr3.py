"""Books from nr.parquet: short unexplained rises (no report of its own or of linked names), hedged with QQQ, fixed share counts, 5 bps a side, borrow 1% a year. Grid, then a rolling chain that picks the version on earlier years only."""
from book import *
r = pd.read_parquet(D / "nr.parquet"); r["z3"] = (r.r3 - r.p3) / r.sd / 1.73; r["z5"] = (r.r5 - r.p5) / r.sd / 2.24; r["z10"] = (r.r10 - r.p10) / r.sd / 3.16; b2 = r.mc >= 2e9; q0 = (r.rep5 == 0) & (r.prep < .1); S = {}
for un, u in (("nas", r.nas & b2), ("all", b2)):
    for zc in ("z3", "z5", "z10"):
        for cut in (1.5, 2.):
            m = u & q0 & (r[zc] > cut); c = cands(r, r[zc].values, m)
            for H in (3, 5, 10):
                x, n = sim(c, K=20, H=H); S[(un, zc, cut, H)] = x
                if cut == 2. or (H == 5 and zc == "z5"): stats(x, None, f"short {un} {zc}>{cut} H{H} avg pos {n[yr >= 2012].mean():.0f}")
m = b2 & q0 & (r.z5 > 2); c = cands(r, r.z5.values, m)
for lab, kw in (("stop 15%", dict(stop=.15)), ("2x costs", dict(cost=1e-3, hcost=1e-3)), ("borrow 5%", dict(bor=.05)), ("no hedge", dict(hedge=False)), ("a day later", dict(lag=1)), ("K 40", dict(K=40)), ("K 10", dict(K=10))): stats(sim(c, **{**dict(K=20, H=5), **kw})[0], None, "all z5>2 H5 " + lab)
m = b2 & (r.rep5 > 0) & (r.z5 > 2); stats(sim(cands(r, r.z5.values, m), K=20, H=5)[0], None, "control: rise WITH own report")
ks = list(S); X = np.column_stack([S[k_] for k_ in ks]); ch = np.zeros(T); pick = []
for y in range(2015, 2027):
    p = (yr >= 2012) & (yr < y); s = X[p].mean(0) / X[p].std(0); j = int(s.argmax()); ch[yr == y] = X[yr == y, j]; pick.append(ks[j])
stats(ch, yr >= 2015, "CHAIN 2015-26"); stats(ch, yr >= 2015, "CHAIN with bills", cash=True); print(pick); np.save(D / "nr3_chain.npy", ch)
