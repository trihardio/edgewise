"""Neural books on five start days, with the lab's nets, the refitted nets and the mean of all eleven. -> data/mix/net.npy; run votes.py mix after it."""
from eng import *
a = np.load(ME / "data/old/net.npy", mmap_mode="r"); b = np.load(ME / "data/new/net.npy", mmap_mode="r"); s = D("new"); o = np.load(ME / "data/old/names.npy"); assert list(o) == s.names; T0 = min(len(a), len(b)); od = pd.DatetimeIndex(np.load(ME / "data/old/days.npy")); k = od.get_indexer(s.days); assert (k >= 0).all(); a = np.asarray(a[k]); b = np.asarray(b)
rk = lambda x: pd.DataFrame(x).rank(axis=1, pct=True).to_numpy("float32"); ra, rb = rk(a), rk(b); m = np.where(np.isfinite(ra) & np.isfinite(rb), (6 * ra + 5 * rb) / 11, np.where(np.isfinite(ra), ra, rb)); np.save(ME / "data/mix/net.npy", m.astype("float32")); np.save(ME / "data/lab_on_new.npy", a.astype("float32"))
pool = np.array(s.g("pool")); smp = np.array(s.a["smp"]); ex = pd.Series(s.rate, s.days); sh = lambda r: (r - ex.reindex(r.index)).mean() / r.std() * 243 ** .5
for nm, net in (("lab nets", a), ("refitted nets", b), ("all eleven", m)):
    n = np.where(pool, net, np.nan)
    for K, keep in ((3, 12), (5, 20), (10, 40)):
        sc = .75 * n + .25 * smp; R = ranks(sc, np.isfinite(sc)); tp = order(sc, pool, K)
        for cx in (1., 2.):
            q = [s.weekly(R, tp, K, keep, off=p, cx=cx)["ret"]["2011":] for p in range(5)]; f = sum(q) / 5; z = st(f); print(f"{nm:14s} {K}/{keep} cx{cx:.0f} one day: {np.mean([st(x)['cagr'] for x in q]):.1f}% ({min(st(x)['cagr'] for x in q):.0f} to {max(st(x)['cagr'] for x in q):.0f}) Sh {np.mean([sh(x) for x in q]):.2f} DD {np.mean([st(x)['dd'] for x in q]):.0f} | five days in one book {z['cagr']:.1f}% Sh {sh(f):.2f} DD {z['dd']:.0f} | {yrs(f)}", flush=True)
