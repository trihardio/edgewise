from rebuild import *
W, r = pd.read_pickle(D / "main.pkl"); L = HERE.parent / "index_options"
lw = pd.read_csv(L / "data/weight_published.csv", index_col=0, parse_dates=True)["weight"]; lab = pd.read_csv(L / "returns_calm_not_asleep.csv", index_col=0, parse_dates=True)["ret"]
Z = pd.read_pickle(D / "rebuild.pkl"); close, fut, idx = Z["close"], Z["fut"], Z["idx"]
j = lw.index.intersection(idx); print("days lab/mine", len(lab), len(r), "| days in lab not mine", list(lab.index.difference(r.index))[:5], "mine not lab", list(r.index.difference(lab.index))[:5])
x, h = book(lw.reindex(idx).fillna(0), fut, close); print("lab weights in my account", stats(x), years(x)); d = pd.concat([x, lab], axis=1).dropna(); print("corr", d.corr().iloc[0, 1], "max gap", (d.iloc[:, 0] - d.iloc[:, 1]).abs().nlargest(4).round(4).to_dict())
m = W.clip(lower=0).round(1).reindex(j); print("weight corr", m.corr(lw[j]), "same", (m == lw[j]).mean(), "within .1", ((m - lw[j]).abs() < .11).mean(), "mean", m.mean(), lw[j].mean())
u = pd.read_parquet(L / "data/panel.parquet", columns=["vx"]).vx; f = pd.concat([u, fut], axis=1).dropna()["2006-09":]; print("futures series corr", f.corr().iloc[0, 1], "mean %/yr", (f.mean() * 25200).round(1).tolist(), "biggest gaps", (f.iloc[:, 0] - f.iloc[:, 1]).abs().nlargest(4).round(3).to_dict())
Wl, _ = choose(Z["S"], Z["allowed"], u.reindex(idx), idx, cost=.001); y, _ = book(Wl, fut, close); print("my code, lab's futures series + cost for the choice", stats(y), years(y)); m2 = Wl.clip(lower=0).round(1).reindex(j); print("weight corr", m2.corr(lw[j]), "corr of returns", y.corr(lab))
