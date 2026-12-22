"""Every rule version over 2011-07..2026-12: daily return and exposure -> data/grid.npz"""
from sim import *
import itertools, time
f = pd.read_parquet(D / "fe.parquet").sort_values("k"); f = f[(f.p >= 2) & ~(f.dv20 < 2e5) & (f.val30 > 25e3)]; f["pm"] = f.val30 / f.mc; a = int(np.searchsorted(days, np.datetime64("2011-07-01")))
V = list(itertools.product((2, 3, 4), (0, .001, .002, .005), (1e9, 2e9, 5e9), (0, 1), (5, 10, 15, 20), (5, 10))); S = np.zeros((T - a, len(V)), "f4"); X = np.zeros((T - a, len(V)), "f4"); info = []; t0 = time.time()
for n, (nod, pm, mc, fr, h, sl) in enumerate(V):
    x = cool(f[(f.nod >= nod) & (f.pm >= pm) & (f.mc < mc) & ((f.fresh > 250) | (fr == 0))]); s, tr, ex = sim(x, h, sl, detail=True, a=a); S[:, n], X[:, n] = s.values, ex; info.append((nod, pm, mc, fr, h, sl, len(tr), 100 * tr.ret.mean()))
    if n % 100 == 0: print(n, round(time.time() - t0), flush=True)
np.savez(D / "grid.npz", S=S, X=X, days=days[a:]); pd.DataFrame(info, columns="nod pm mc fresh h slots n tr".split()).to_csv(D / "grid_info.csv", index=False)
