"""Luck check of the WHOLE procedure: slide the VIX-futures returns against all signals by a random offset, redo the yearly choice among 4,800 versions, chain again."""
from final import *
cols, W, X, ix = versions(); y_ = ix.year; ys = np.arange(y_[0], 2027); st_ = np.array([np.searchsorted(y_, y) for y in ys]); n = 96
S = np.sign(W).astype("float32"); g = np.abs(W); h = np.zeros_like(g); h[:, 1:] = g[:, :-1]; hh = np.zeros_like(g); hh[:, 1:] = h[:, :-1]
cost = np.abs(np.diff(h, axis=1, prepend=0)) * .001 * Z + h * .0001 * Z; D = np.zeros_like(hh); sg = np.array([c[-1] for c in cols], "float32")[:, None]; D = hh * sg * Z; del S, W, X, h
act = np.cumsum(np.add.reduceat((hh > 0).astype("float32"), st_, axis=1), 1); vx = P.vx.fillna(0).reindex(ix).to_numpy("float32")
def run(v):
    A = D * v - cost; s1 = np.cumsum(np.add.reduceat(A, st_, axis=1), 1); s2 = np.cumsum(np.add.reduceat(A * A, st_, axis=1), 1); o = []
    for y in range(2010, 2027):
        j = y - ys[0] - 1; N = st_[j + 1]; m = s1[:, j] / N; sd = np.sqrt(np.maximum(s2[:, j] / N - m * m, 1e-12)); q = np.argsort(-np.where(act[:, j] > 60, m / sd, -9))[:n]; a = st_[j + 1]; b = st_[j + 2] if j + 2 < len(st_) else len(ix); o.append(A[q, a:b].mean(0))
    x = np.concatenate(o); i19 = np.searchsorted(ix[st_[2010 - ys[0]]:], pd.Timestamp("2019-01-01")); return x.mean() / x.std() * 252 ** .5, x[i19:].mean() / x[i19:].std() * 252 ** .5, x.mean() * 25200
real = run(vx); r = np.random.default_rng(11); z = np.array([run(np.roll(vx, r.integers(250, len(vx) - 250))) for _ in range(int(sys.argv[1]))])
print("whole procedure, futures at 0.3x: real Sharpe, since 2019, excess % a year:", np.round(real, 2)); print("slid in time,", len(z), "runs: median", np.median(z, 0).round(2), "95th", np.quantile(z, .95, 0).round(2), "share as good", (z >= np.array(real)).mean(0).round(3))
