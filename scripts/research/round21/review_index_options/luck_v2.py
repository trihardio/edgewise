"""Redo the whole choice on futures returns slid against the signals; the book is priced in slid futures too, so the real run is repriced the same way."""
import sys; from rebuild_v2 import *
q = pd.read_pickle(D / "v2.pkl"); S = np.load(D / "S_v2.npy"); fut, cal, al, W, b = (q[k] for k in ("fut", "cal", "al", "W", "b"))
def bk(W, f): h = (W.round(1).shift(2).fillna(0) * .5); return (-h * f - .001 * h.diff().abs().fillna(0))["2010":]
sr = lambda z: z.mean() / z.std() * 252**.5
f = fut.reindex(cal).fillna(0); real = bk(W, f); R = [sr(real), sr(real["2019":]), real.mean() * 252]; i0 = cal.searchsorted(pd.Timestamp("2006-09-01")); g = np.random.default_rng(21); o = []
for k in range(200):
    v = f.values.copy(); v[i0:] = np.roll(v[i0:], g.integers(250, len(v) - i0 - 250)); z = pd.Series(v, cal); y = bk(choose(S, al, z, cal)[0], z); o.append([sr(y), sr(y["2019":]), y.mean() * 252])
o = np.array(o); print("real", np.round(R, 3), "median", np.nanmedian(o, 0).round(3), "as good", (o >= R).mean(0), "runs", len(o))
w = W["2010":].values; z = np.array([sr(bk(pd.Series(np.roll(w, g.integers(250, len(w) - 250)), W["2010":].index), f)) for _ in range(1000)]); print("weights slid in time: as good", (z >= R[0]).mean())
