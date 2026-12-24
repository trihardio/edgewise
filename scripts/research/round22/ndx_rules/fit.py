"""Who is named next? Walk-forward ranking of companies outside the S&P 1500. Each January refit on earlier years only.
 -> data/score.parquet (s, j, p, y, on, r1, lm, dv) for the best 60 names of every session, 2021 on. usage: fit.py [first test year]"""
import sys
from panel import *
sys.path.insert(0, str(H.parent / "nasdaq_small")); import gbm
from scipy.optimize import minimize
X = ["lm", "p500", "p400", "p600", "q1", "ttm", "since", "age", "fil", "to", "fl", "left", "r21", "r126", "r252", "pr", "reit", "bank", "bio", "ener", "util", "tech", "mlp"]
def load(y0, y1, cols=None):
    q = pd.concat([pd.read_parquet(f) for f in sorted(D.glob("cand_*.parquet")) if int(f.stem.split("_")[1]) >= y0 and int(f.stem.split("_")[2]) <= y1], ignore_index=True)
    c = q.sic.values; q["fl"] = (np.log(q.flt.clip(1e5)) - q.lm).astype("f4"); q["reit"] = c == 6798; q["bank"] = (c >= 6000) & (c < 6300); q["bio"] = (c >= 2833) & (c <= 2836); q["ener"] = ((c >= 1300) & (c < 1400)) | (c == 2911); q["util"] = (c >= 4900) & (c < 5000); q["tech"] = ((c >= 7370) & (c < 7380)) | ((c >= 3570) & (c < 3700)); q["mlp"] = (c == 4922) | (c == 6221)
    return q
def rows(q, seed=0, neg=60):
    """evenings on which at least one outsider was named: all picks, and up to `neg` others for each"""
    g = np.random.default_rng(seed); hot = q[q.y > 0].groupby("s").size(); w = q[q.s.isin(hot.index)]; keep = (w.y > 0) | (g.random(len(w)) < (neg * w.s.map(hot).values / w.groupby("s").s.transform("size").values)); return w[keep]
def lin(q, mu=None):
    f = np.column_stack([q.lm - np.log(2e10), (q.lm - np.log(2e9)).abs(), (q.lm - np.log(8e9)).clip(0), q.p400.fillna(0), q.p600.fillna(0), q.p500.fillna(0), q.q1 > 0, q.ttm > 0, (q.q1 > 0) & (q.ttm > 0), np.log1p(q.since.clip(0, 2500)), q.since.between(0, 65), q.age < 250, q.age.between(250, 400), np.log(q.age.clip(1, 4000)), q.fil <= 25, q.to.clip(-3, 3), q.to < -.3, q.fl.fillna(-1).clip(-3, .7), q.left < 260, q.r21.clip(-.5, .5), q.r126.clip(-1, 1), q.r252.clip(-1.5, 1.5), q.pr.clip(1, 6)] + [q[k] for k in ("reit", "bank", "bio", "ener", "util", "tech", "mlp")]).astype("f8"); f = np.nan_to_num(f)
    if mu is None: mu = (f.mean(0), f.std(0) + 1e-9)
    return np.column_stack([(f - mu[0]) / mu[1], np.ones(len(f))]), mu
def logit(F, y, lam=3.):
    def f(b): e = F @ b; p = 1 / (1 + np.exp(-e)); r = np.r_[np.full(F.shape[1] - 1, lam), 0]; return np.logaddexp(0, e).sum() - e @ y + .5 * (r * b * b).sum(), F.T @ (p - y) + r * b
    return minimize(f, np.zeros(F.shape[1]), jac=True, method="L-BFGS-B", options=dict(maxiter=300)).x
if __name__ == "__main__":
    q = load(2019, 2026); q["yr"] = yr[q.s.values]; print("columns ok", len(q), q.isna().mean().loc[lambda x: x > .01].round(3).to_dict()); out = []
    for Y in range(2021, 2027):
        tr = rows(q[q.yr < Y]); te = q[q.yr == Y]; F, mu = lin(tr); y = (tr.y > 0).values.astype("f8"); b = logit(F, y); G, _ = lin(te, mu); pl = G @ b
        B, E = gbm.bins(tr[X].astype("f4").values); Bt, _ = gbm.bins(te[X].astype("f4").values, E); pg = np.mean([gbm.predict(Bt, gbm.fit(B, (y - y.mean()).astype("f4"), ntree=250, depth=4, lr=.06, lam=20., minleaf=25, col=.5, row=.6, seed=k)) for k in range(3)], axis=0)
        t = te[["s", "j", "y", "on", "r1", "lm", "to", "q1", "ttm"]].copy(); t["pl"] = pl; t["pg"] = pg; g = t.groupby("s"); t["rl"] = g.pl.rank(ascending=False); t["rg"] = g.pg.rank(ascending=False); t["rm"] = (t.rl + t.rg); t["rm"] = t.groupby("s").rm.rank(method="first")
        n = t[t.y > 0]; print(Y, "train picks", int(y.sum()), "| picks", len(n), "of", int(g.size().mean()), "a day | median rank line %.0f trees %.0f both %.0f" % (n.rl.median(), n.rg.median(), n.rm.median()), "| share in the first 10/25/50: line", *[round((n.rl <= k).mean(), 2) for k in (10, 25, 50)], "trees", *[round((n.rg <= k).mean(), 2) for k in (10, 25, 50)], "both", *[round((n.rm <= k).mean(), 2) for k in (10, 25, 50)], flush=True)
        out.append(t[(t.rm <= 60) | (t.rl <= 60) | (t.rg <= 60) | (t.y > 0)])
    pd.concat(out).to_parquet(D / "score.parquet"); k = "size |size-2bn| over8bn p400 p600 p500 q1>0 ttm>0 both since fresh age<250 age250-400 lage newrep turn turn< float left r21 r126 r252 price reit bank bio ener util tech mlp 1".split(); o = np.argsort(-np.abs(b[:-1])); print("line, last fit:", " ".join(f"{k[i]}{b[i]:+.2f}" for i in o[:20]))
