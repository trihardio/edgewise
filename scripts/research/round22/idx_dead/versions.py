"""Old against repaired table over every version of each book, not only the yearly choice: average yearly return and the share of versions the repair lowers. Less luck than one chain."""
import pathlib, numpy as np, pandas as pd
D = pathlib.Path("scripts/research/round22/idx_dead/data"); O = D / "out"; m = lambda v, f: D / f"mirror/{v}/scripts/research/round19/{f}"
G = {"Leaders (1,440)": lambda v: pd.read_parquet(m("old", "review_idx52w/data/m4.parquet")) if v == "old" else pd.concat([pd.read_parquet(O / f"L_new_none_{q}.parquet") for q in (.85, .9, .95)], axis=1),
     "Neural (144)": lambda v: pd.read_parquet(O / f"N_{v}_grid.parquet"), "Trend State (144)": lambda v: pd.read_parquet(m(v, "review_rescue_stocks/data/grid_splice.parquet")), "Rescue (144)": lambda v: pd.read_parquet(m(v, "review_rescue_stocks/data/grid_rescue.parquet"))}
c = lambda r: 100 * ((1 + r.astype(float)).prod() ** (242 / len(r)) - 1); rows = []
for n, f in G.items():
    a, b = f("old"), f("new"); b = b[a.columns]
    for e, s in {"2011-19": slice("2011", "2019"), "2020-26": slice("2020", "2026-12-21"), "2011-26": slice("2011", "2026-12-21")}.items(): x, y = c(a[s]), c(b[s]); rows.append((n, e, round(x.mean(), 1), round(y.mean(), 1), round((y - x).mean(), 1), round(100 * (y < x).mean()), round((y - x).std(), 1)))
t = pd.DataFrame(rows, columns=["book", "years", "old table", "repaired", "change", "% of versions lowered", "spread of the change"]); print(t.to_string(index=False)); t.to_csv(D.parent / "versions.csv", index=False)
