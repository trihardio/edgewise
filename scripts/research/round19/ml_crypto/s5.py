"""Stage 5: what does each hourly fact earn before costs, by holding time? (steps of 8 hours, filled one hour late)"""
from eng8 import *
p = P8(); X, cols = load8(p, daily=False); print(X.shape)
out = {}
for H in (1, 3, 9, 21, 42):
    F = pd.DataFrame(Rff(p, X, cols, H, 0).F, p.idx, cols); out[H] = F["2020-10":]
sr = lambda x: x.mean() / x.std() * (3 * 365) ** .5
T = pd.concat({(H, a): sr(F[b:c]) for H, F in out.items() for a, b, c in (("20-22", "2020-10", "2022"), ("23-26", "2023", "2026"))}, axis=1)
T["m"] = T.xs("23-26", axis=1, level=1).mean(axis=1); print(T.sort_values("m").round(1).to_string())
pd.to_pickle(out, ME / "data/F8.pkl")
