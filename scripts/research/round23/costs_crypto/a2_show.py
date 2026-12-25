from acc import *
X = pd.concat([pd.read_pickle(p) for p in sorted((ME / "data").glob("a2_*.pkl"))], axis=1); BK = [b for b in ALL if b in X.columns.get_level_values(0)]; rows = []
cl = [c[1:4] for c in X.columns if c[0] == BK[0] and c[1] != "live" and c[4] == 1]
for f, q, e in cl:
    r = dict(form=f"{f} {q} {'edge' if e == 'edge' else 'tgt'}")
    for k in (1, 2):
        G = [gain(X[b, f, q, e, k].dropna(), X[b, "live", 0, 0, k].dropna()) for b in BK]
        if k == 1: r |= {b: round(g[0], 1) for b, g in zip(BK, G)}
        r[f"avg{k}"] = np.mean([g[0] for g in G]); r[f"t{k}"] = np.mean([g[1] for g in G]); r[f"min{k}"] = min(g[0] for g in G)
    rows.append(r)
T = pd.DataFrame(rows); T["s"] = T.avg1 + T.avg2; pd.set_option("display.width", 250); print(T.sort_values("s", ascending=False).drop(columns="s").round(1).head(int(sys.argv[1]) if len(sys.argv) > 1 else 14).to_string(index=False)); T.to_csv(ME / "data/a2_table.csv")
