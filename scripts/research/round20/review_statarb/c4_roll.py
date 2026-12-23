import sys, itertools, numpy as np, pandas as pd
from c3_sim import *
name = sys.argv[1] if len(sys.argv) > 1 else "ev_0.001_0.parquet"
e = load(name); V = {}
for st, H, top, tgt, six in itertools.product(SETS, HS, [20, 40, 100], [1, 0], [0, 1]):
    V[(st, H, top, tgt, six)] = sim(e, st, H, top, tgt, six)
keys = list(V); M = np.array([V[k] for k in keys]); np.save(OUT / ("V_" + name.replace(".parquet", ".npy")), M)
yr = idx.year.to_numpy()
sh = lambda A: A.mean(1) / (A.std(1) + 1e-12)
ch = np.zeros(ND)
for y in range(2021, 2028):
    A = M[:, yr < y]; k = int(np.argmax(sh(A)));
    if y < 2027: ch[yr == y] = M[k, yr == y]
    print(y, keys[k], round(sh(A)[k] * 19.1, 2), "" if y == 2027 else years(M[k])[y])
c = ch[yr > 2020]; print("chain", {k: round(v, 2) for k, v in stats(c).items()}, years(c, idx[yr > 2020]))
g = np.array([stats(M[i, yr > 2020])["cagr"] for i in range(len(M))]); print("all versions 2021-26 cagr min/med/max", g.min().round(1), np.median(g).round(1), g.max().round(1), (g > 0).sum())
pd.DataFrame({"date": idx[yr > 2020].date, "ret": c}).to_csv(OUT / ("chain_" + name.replace(".parquet", ".csv")), index=False)
picks = {2021: ("7/10/14/20", 12, 100, 1, 0), 2022: ("5", 12, 100, 1, 0), 2023: ("5/10", 1, 100, 1, 0), 2024: ("5/10", 12, 40, 1, 0), 2025: ("5/10", 1, 40, 1, 0), 2026: ("5/10", 12, 40, 1, 1)}
lp = np.concatenate([V[picks[y]][yr == y] for y in picks]); print("lab picks", {k: round(v, 2) for k, v in stats(lp).items()}, years(lp, idx[yr > 2020]))
lab = pd.read_csv(OUT.parents[1] / "statarb/returns_crash_net.csv", parse_dates=["date"]).set_index("date").ret
print("lab csv", {k: round(v, 2) for k, v in stats(lab).items()}, years(lab.to_numpy(), lab.index))
print("corr lab csv vs my lab-pick chain", np.corrcoef(lab.reindex(idx[yr > 2020]).fillna(0), lp)[0, 1].round(3), "vs my own chain", np.corrcoef(lab.reindex(idx[yr > 2020]).fillna(0), c)[0, 1].round(3))
