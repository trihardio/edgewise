from acc import *
X = pd.concat([pd.read_pickle(p) for p in sorted((ME / "data").glob("a3_*.pkl"))], axis=1); BK = [b for b in ALL if b in X.columns.get_level_values(0)]; rows = []
for f, q in dict.fromkeys(c[1:3] for c in X.columns if c[1] != "live"):
    r = dict(form=f"{f} {q}")
    for k in (1, 2):
        G = [gain(X[b, f, q, k].dropna(), X[b, "live", 0, k].dropna()) for b in BK]
        if k == 1: r |= {b: round(g[0], 1) for b, g in zip(BK, G)}
        r[f"avg{k}"] = np.mean([g[0] for g in G]); r[f"t{k}"] = np.mean([g[1] for g in G]); r[f"min{k}"] = min(g[0] for g in G)
    rows.append(r)
T = pd.DataFrame(rows); T["fam"] = T.form.str.split().str[0]; T["s"] = T.avg1 + T.avg2; pd.set_option("display.width", 250); print(T.sort_values("s", ascending=False).groupby("fam", sort=False).head(2).drop(columns=["s", "fam"]).round(1).to_string(index=False)); T.to_csv(ME / "data/a3_table.csv")
