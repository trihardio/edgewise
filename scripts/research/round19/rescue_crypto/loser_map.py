"""Which rules lose before costs, every year, so their mirror could pay? Numbers are in the rule's OWN direction, funding in."""
from common import *
H = [4, 24, 72, 168, 336, 720]
idx = pd.read_parquet(DATA / "market.parquet").index
x = pd.concat([pd.read_parquet(p) for p in sorted((DATA / "ev").glob("*.parquet"))], ignore_index=True)
x["rule"] = x["rule"].astype("category"); x["key"] = x["key"].astype("category")
t = idx[x["e"]]
x["yr"] = t.year.astype("int16"); x["wk"] = ((t - idx[0]).days // 7).astype("int16")
x["tier"] = np.where(x["rank"] <= 40, "1-40", np.where(x["rank"] <= 100, "41-100", "101-250"))
x.to_parquet(DATA / "events_all.parquet")
print(len(x), x["yr"].value_counts().sort_index().to_dict())
rows = []
for (ru, ti), g in list(x.groupby(["rule", "tier"], observed=True)) + [((r, "all"), g) for r, g in x.groupby("rule", observed=True)]:
    sd = g["side"].iloc[0]
    for q in H:
        for nm, y in (("rel", sd * (g[f"r{q}"].clip(upper=3) - g[f"m{q}"] - g[f"f{q}"])), ("raw", sd * (g[f"r{q}"].clip(upper=3) - g[f"f{q}"]))):
            ok = y.notna(); y = y[ok]
            if len(y) < 60:
                continue
            blk = g["wk"][ok] // max(1, q // 168)
            r = (y - y.mean()).groupby(blk).sum()
            m, se = y.mean(), np.sqrt((r ** 2).sum()) / len(y)
            by = y.groupby(g["yr"][ok]).mean()
            rows.append((ru, ti, q, nm, len(y), m * 100, m / se, (by < 0).sum(), len(by), y.median() * 100, " ".join(f"{v*100:+.1f}" for v in by)))
r = pd.DataFrame(rows, columns="rule tier h kind n mean% t neg_years years median% by_year".split())
r.to_csv(HERE / "loser_map.csv", index=False)
