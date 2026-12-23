"""Each fact as a neutral book on the 8-hour grid: gross return by year (no costs), Sharpe, cost at taker for a smoothed version."""
from book import *
z = np.load(D/"Y.npz"); nm = (D/"X.txt").read_text().split(); X = np.load(D/"X.npy", mmap_mode="r"); ii, gg = z["i"].astype(int), z["g"]; G = Grid(8, 100); rows = []
for j, n in enumerate(nm):
    if n.startswith("m_"): continue
    W = neutral(G, put(G, np.asarray(X[:, j]), ii, gg)); o = G.run(W); gd = G.daily(o[1]+o[3]); f = 80; tv = o[2].sum()/(ND-f)*365
    rows.append((n, gd[f:].mean()/gd[f:].std()*365**.5, gd[f:].mean()*36500, tv, gd[f:].mean()*365/tv*1e4, *[gd[DYR == y].mean()/gd[DYR == y].std()*365**.5 for y in range(2020, 2027)]))
R = pd.DataFrame(rows, columns="fact SR ann turn bp_per_turn 20 21 22 23 24 25 26".split()).round(1); R["a"] = R.SR.abs(); R = R.sort_values("a", ascending=False).drop(columns="a"); R.to_csv(D/"fac.csv", index=False); print(R.head(45).to_string(index=False))
