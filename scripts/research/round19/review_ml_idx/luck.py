"""Own luck checks: slow random ranks, market exposure, average over net sets and starting days for the two fixed shapes."""
from rolling import *
from cross import lab; from sim import _z
g = load("a")[1]; own = {t: scores(t)[0]["sm"] for t in "pqrsu"}; own["all"] = scores("fin")[0]["sm"]
c = lambda r: (100 * ((1 + r).prod() ** (242 / len(r)) - 1), r.mean() / r.std() * 242 ** .5, 100 * ((1 + r).cumprod() / (1 + r).cumprod().cummax() - 1).min())
X = pd.Series(_z["X"][:T].astype(float), days).pct_change(); sg = np.load(ME / "data/facts.npz"); st = np.full((T, len(names)), np.nan); st[sg["i"], sg["j"]] = sg["sg"]; st = pd.DataFrame(st).rank(axis=1, pct=True).to_numpy(); Un = np.isfinite(own["p"])
for nm, K in (("ten", dict()), ("three", dict(n=3, keep=12, use_gate=False))):
    z = np.array([[c(sim(s, g, **K, off=o)) for o in range(5)] for s in own.values()]); print(nm, "own sets x 5 start days: a year mean", z[:5, :, 0].mean().round(1), "range", z[:5, :, 0].min().round(1), z[:5, :, 0].max().round(1), "Sharpe", z[:5, :, 1].mean().round(2), "worst fall mean/worst", z[:5, :, 2].mean().round(1), z[:5, :, 2].min().round(1), "| five sets averaged:", z[5].mean(0).round(2))
    z = np.array([c(sim(lab(), g, **K, off=o)) for o in range(5)]); print(nm, "lab scores, my simulator, 5 start days", z.mean(0).round(2), z[:, 0].round(1))
    r = sim(own["all"], g, **K); print(nm, "own, all sets", stat(r)); x = X.reindex(r.index).fillna(0); rm, xm = (1 + r).resample("ME").prod() - 1, (1 + x).resample("ME").prod() - 1; print("  beta day/month to IHSG", round(r.cov(x) / x.var(), 2), round(rm.cov(xm) / xm.var(), 2)); w = own["all"]
    for l, k in (("2x", dict(cost=2.)), ("Rp 1 bn", dict(acct=1e9)), ("Rp 5 bn", dict(acct=5e9)), ("one day late", dict(late=1)), ("avg price from 2020", dict(fill="vw"))): print("  ", l, stat(sim(w, g, **K, **k), 0))
    q = {"any": Un, "strongest fifth": Un & (st >= .8)}
    for l, m in q.items():
        o = []
        for seed in range(12):
            rng = np.random.default_rng(seed); v = np.empty(Un.shape, np.float32); v[0] = rng.normal(size=Un.shape[1])
            for t in range(1, T): v[t] = .985 * v[t - 1] + .1726 * rng.normal(size=Un.shape[1])
            o.append(c(sim(np.where(m, v, np.nan), g, **K))[0])
        print("  random", l, np.percentile(o, [5, 50, 95]).round(1), flush=True)
