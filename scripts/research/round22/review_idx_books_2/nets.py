"""Score of the nets that lab idx_dead refitted on the repaired table, put on that table with my own mapping: data/net_new_<seed>.npy, and net_new_refit.npy (mean of the five)."""
from vb import *
Q = TAB["new"].parents[1] / "round19/review_ml_idx/data"; z = np.load(TAB["new"] / "data/panel.npz"); days = pd.DatetimeIndex(z["days"]); col = {str(n): k for k, n in enumerate(z["names"])}
p = np.load(Q / "panel.npz"); f = np.load(Q / "facts.npz"); r = days.get_indexer(pd.DatetimeIndex(p["days"]))[f["i"]]; c = np.array([col.get(str(n), -1) for n in p["names"]])[f["j"]]; tot = 0
for s in "pqrsu":
    g = np.load(Q / f"pred_{s}.npy", mmap_mode="r"); one = 0
    for k in range(g.shape[0]):
        v = np.asarray(g[k]); ok = (r >= 0) & (c >= 0) & np.isfinite(v); m = np.full((len(days), len(col)), np.nan, "float32"); m[r[ok], c[ok]] = v[ok]; one = one + pd.DataFrame(m).rank(axis=1, pct=True).to_numpy("float32")
    np.save(ME / f"data/net_new_{s}.npy", one / g.shape[0]); tot = tot + one / g.shape[0]
np.save(ME / "data/net_new_refit.npy", tot / 5); l = np.load(ME.parent / "idx_books_2/data/new/net.npy", mmap_mode="r"); a = tot / 5; k = np.isfinite(a) & np.isfinite(l); print("groups", g.shape, "| against the lab's net.npy: corr", np.corrcoef(a[k], l[k])[0, 1], "largest gap", np.abs(a[k] - l[k]).max(), "cells", k.sum(), np.isfinite(a).sum(), np.isfinite(l).sum())
