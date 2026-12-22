from dipbook import *
import itertools, warnings; warnings.filterwarnings("ignore")
ci = {c: k for k, c in enumerate(px.columns)}; LQ = liq.to_numpy()
i = np.clip((d.t_dec // 86400).astype(int).to_numpy() - I0, 0, ND - 1); j = np.array([ci.get(c, -1) for c in d.coin]); d["lq"] = np.where(j >= 0, LQ[i, j], 999)
rows, X = [], {}
def flt(lv, top): return lambda f: (f.lq <= top) & ((lv == "all") | f.level.isin(["order block", "fair value gap"]))
for k, col, sl, lv, top in itertools.product((1, 3, 7, 14), ("L_hold", "L_prot"), (40, 100), ("all", "zone"), (50, 100, 250)):
    r, n, g, nt = sim(mom(k), col, sl, keep=flt(lv, top)); X[len(rows)] = r; rows.append(dict(k=k, col=col, slots=sl, lv=lv, top=top, n=n, gross=round(g.mean(), 2), **stats(r)))
t = pd.DataFrame(rows); t.to_csv(H / "data/dipgrid.csv", index=False); X = pd.DataFrame(X); X.to_parquet(H / "data/dipgrid.parquet")
print("median Sharpe", t.sh.median(), "max", t.sh.max(), "share>0", (t.cagr > 0).mean().round(2)); print(t.groupby("col").sh.median().to_dict(), t.groupby("k").sh.median().to_dict(), t.groupby("top").sh.median().to_dict(), t.groupby("lv").sh.median().to_dict())
print(t.sort_values("sh", ascending=False).head(5).to_string())
ch = []
for y in range(2021, 2027):
    tr = X[X.index.year < y]; b = (tr.mean() / tr.std()).nlargest(10).index; ch.append(X.loc[X.index.year == y, b].mean(axis=1))
ch = pd.concat(ch); print("ROLLING best-10", stats(ch))
