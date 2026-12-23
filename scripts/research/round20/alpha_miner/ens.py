"""All bags of one kind averaged into one account; checks: by year, 2x cost, a day late, without the best year, long and short side, coins, December 2026. ens.py kind [save]"""
import sys; kind = sys.argv[1]
from am import *
def slow(W, sp): return pd.DataFrame(W).ewm(span=sp, adjust=False).mean().to_numpy(np.float32) if sp > 1 else W
def load(kind, P): fs = sorted((ME / "data").glob(f"bag_{kind}_*.npy")); return fs, sum(np.load(f, mmap_mode="r")[:P.T] for f in fs) / len(fs)
if __name__ == "__main__":
    P = Panel(end="2026-12-22"); fs, M = load(kind, P); f0 = P.idx.searchsorted(pd.Timestamp("2026-12-01")); a0 = P.idx.searchsorted(pd.Timestamp("2022-01-01")) - 1; g = np.abs(M).sum(1); print(kind, len(fs), "bags; gross after netting", g[a0:f0].mean().round(2)); E = "2026-11-30"
    M = M / g[a0:f0].mean(); W = slow(M, 5)
    for sp in (1, 5, 15): x, tu = P.pnl(slow(M, sp)); log(f"ens {kind}", f"{kind} {len(fs)} bags slow{sp} turn{tu['2022':].mean():.2f}", x[:E])
    x, _ = P.pnl(W)
    for nm, k, lag in (("free", 0, 0), ("2x cost", 2, 0), ("3x cost", 3, 0), ("one day late", 1, 1), ("three days late", 1, 3)): log(f"ens {kind}", f"{kind} {nm}", P.pnl(W, k, lag)[0][:E])
    r = np.array(np.load(P.D / "ret.npy", mmap_mode="r")[:, :P.T]); y = x["2022":E]; b = pd.Series(np.where(P.u[:, :-1].sum(0) > 0, np.nanmean(np.where(P.u, r, np.nan)[:, 1:], axis=0), 0), P.idx[1:]).reindex(y.index); print("beta to the pool", round(np.cov(y, b)[0, 1] / b.var(), 3), "corr", round(y.corr(b), 2), "net exposure mean/abs", W[a0:f0].sum(1).mean().round(3), np.abs(W[a0:f0].sum(1)).mean().round(3), "gross p5/p95", np.percentile(np.abs(W[a0:f0]).sum(1), (5, 95)).round(2), "largest coin", np.abs(W[a0:f0]).max(1).mean().round(3), "coins >0.1%", (np.abs(W[a0:f0]) > .001).sum(1).mean().round())
    for s, Q in (("longs", np.maximum(W, 0)), ("shorts", np.minimum(W, 0))): z = P.pnl(Q)[0]["2022":E]; print(s, "mean % a year", round(z.mean() * 36500, 1), "less pool move", round((z - (np.r_[0, Q[:-1].sum(1)][P.idx.searchsorted(y.index)]) * b.fillna(0)).mean() * 36500, 1))
    f = np.einsum("tn,nt->t", np.vstack([W[:1] * 0, W[:-1]]), np.load(P.D / "fp.npy", mmap_mode="r")[:, :P.T]); print("funding paid, % a year", round(f[a0:f0].mean() * 36500, 1))
    c = (np.vstack([W[:1] * 0, W[:-1]]) * P.net.T)[a0:f0].sum(0); o = np.argsort(-c); print("best coins", [(P.cols[i].split(":")[1], round(float(c[i]) * 100, 1)) for i in o[:5]], "coins up", (c > 0).sum(), "of", (c != 0).sum(), "sum", (c.sum() * 100).round())
    q = y.resample("YE").sum(); best = q.idxmax().year; z = y[y.index.year != best]; print("without", best, {k: round(float(v), 2) for k, v in stat(z).items()}); m = (1 + y).resample("ME").prod() - 1; print("months up", (m > 0).mean().round(2), "worst month", m.min().round(3), "days up", (y > 0).mean().round(3)); wk = (1 + y).resample("W").prod() - 1; print("weekly t", round(wk.mean() / wk.std() * len(wk) ** .5, 2), len(wk), "weeks")
    d = x["2026-12-01":]; print("DECEMBER 2026 (never read by the search):", round(((1 + d).prod() - 1) * 100, 2), "% in", len(d), "days, pool", round(((1 + pd.Series(np.nanmean(np.where(P.u, r, np.nan), axis=0), P.idx).reindex(d.index)).prod() - 1) * 100, 1))
    if len(sys.argv) > 2: x["2022":].rename("ret").rename_axis("date").to_csv(ME / f"returns_{sys.argv[2]}.csv")
