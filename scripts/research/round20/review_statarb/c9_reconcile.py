"""Crash Net: rebuild the lab's portfolio convention (memecoins take up ranks but are not traded, every order weighs 1/top) and compare the chain with the lab's csv."""
import itertools
from c3_sim import *
from c5_picks import LAB
yr = idx.year.to_numpy(); k = yr > 2020; e = load("ev_0.001_0_memes.parquet"); me = set(pd.read_csv(OUT / "memes.csv").iloc[:, 0])
um = pd.read_parquet(OUT / "uni_memes.parquet"); um = um[um.rk <= 40]; um["me"] = um.sym.isin(me); g = um.groupby("day").me.sum(); print("memecoins inside the top 40, mean by year", g.groupby(g.index.year).mean().round(1).to_dict(), "on 2025-10-10", int(g.loc["2025-10-10"].iloc[0] if hasattr(g.loc["2025-10-10"], "iloc") else g.loc["2025-10-10"]))
e = e[~e.sym.isin(me)].copy(); e["n"] = 1000   # min(n, top) = top
V = {q: sim(e, *q) for q in itertools.product(SETS, HS, [20, 40, 100], [1, 0], [0, 1])}; K = list(V); M = np.array([V[q] for q in K]); lab = pd.read_csv(OUT.parents[1] / "statarb/returns_crash_net.csv", parse_dates=["date"]).set_index("date").ret.reindex(idx[k]).fillna(0).to_numpy()
a = np.concatenate([V[LAB[y]][yr == y] for y in LAB]); print("lab picks, lab weights:", {q: round(v, 2) for q, v in stats(a).items()}, years(a, idx[k]), "corr with lab csv", round(np.corrcoef(a, lab)[0, 1], 3), "| lab csv", {q: round(v, 2) for q, v in stats(lab).items()})
c = np.zeros(ND)
for y in range(2021, 2027): A = M[:, yr < y]; i = int(np.argmax(A.mean(1) / A.std(1))); c[yr == y] = M[i, yr == y]; print(y, K[i], end="; ")
print("\nown choice, lab weights:", {q: round(v, 2) for q, v in stats(c[k]).items()}, years(c[k], idx[k])); np.save(OUT / "V_labweights.npy", M)
