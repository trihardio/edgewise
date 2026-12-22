from a3 import *
r, T = chain(); T["v"] = [M.key[k].split(":")[0] for k in T.k]; T["y"] = (D0 + pd.to_timedelta(T.day, unit="D")).dt.year
print(T.pivot_table(index="v", columns="y", values="R", aggfunc=["size", "mean"]).round(2).to_string())
ld = lead(); T["lead"] = np.where(ld[T.k] <= 1, "first venue", "older elsewhere"); print(T.groupby(["v", "lead"]).R.agg(["size", "mean"]).round(3).to_string())
g = T.groupby("k").R.sum().sort_values(ascending=False); print("top10 coins R", round(g[:10].sum(), 1), "of", round(g.sum(), 1)); m = ~T.k.isin(g.index[:10]); print("R without them", round(T.R[m].mean(), 3))
e = T.groupby("day").R.mean(); print("day clusters", len(e), "t", round(e.mean() / e.std() * len(e) ** .5, 2)); w = T.groupby(T.day // 7).R.mean(); print("week clusters", len(w), "t", round(w.mean() / w.std() * len(w) ** .5, 2))
