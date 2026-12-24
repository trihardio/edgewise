"""First traded minute (Kaggle, Nov 2021 to 6 Jan 2023) against the table's open, on the days the two books buy and sell."""
from vb import *
t = Table("new", ["new_refit"]); W1 = np.load(ME / "data/W3_new_refit.npz")["new"]; W3 = np.load(ME / "data/n3W_new_new_refit.npy"); base = RES.parents[1] / "data/cache/kaggle_ihsg/minutes"; a, b = t.at("2021-11-02"), t.at("2023-01-07"); FM = np.full((t.T, t.N), np.nan); LO, C = t.a["L"], t.a["C"]; n = 0
for j in np.flatnonzero(((W1[a - 2:b] > 0) | (W3[a - 2:b] > 0)).any(0)):
    p = base / f"{t.names[j]}.csv"
    if not p.exists(): continue
    x = pd.read_csv(p, header=0, usecols=[0, 1, 4, 5], names=["t", "o", "c", "v"]); x = x[(x.v > 0) & (x.o > 0)]; g = x.groupby(pd.to_datetime(x.t.str[:10])); i = t.days.get_indexer(g.o.first().index); k = i >= 0; r = g.o.first().to_numpy() / g.c.last().to_numpy(); FM[i[k], j] = r[k] * C[i[k], j]; n += 1
FM = np.where((FM >= LO * .995) & (np.abs(FM / t.a["O"] - 1) < .25), FM, np.nan); e = 100 * (FM / t.a["O"] - 1); e[:a] = e[b:] = np.nan; print("names with minutes", n)
for nm, W, bd in (("Vote Book", W1, .01), ("Neural Three", W3, .01)):
    d = np.zeros_like(W); d[1:] = W[:-1]; d[1:] -= np.vstack([W[:1] * 0, W[:-2]])
    for s, k in (("buys", d > bd), ("sales", d < -bd)): v = e[k & np.isfinite(e)]; dy = pd.Series(v, np.nonzero(k & np.isfinite(e))[0]).groupby(level=0).mean(); print(f"{nm} {s}: {len(v)} on {len(dy)} days, first minute against the table's open {v.mean():+.2f}% (by day t {dy.mean() / dy.std() * len(dy) ** .5:.1f}), median {np.median(v):+.2f}%")
