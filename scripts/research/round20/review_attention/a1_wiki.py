"""Look at the page view files by year: rows, missing days, holes, level jumps; and compare a few ids with a fresh query later."""
import pandas as pd, numpy as np, pathlib
D = pathlib.Path(__file__).parents[1] / "attention/data"
for n in ("wiki_coin", "wiki_coin_extra", "wiki_idx_en", "wiki_idx_id"):
    x = pd.read_parquet(D / f"{n}.parquet", columns=["d", "h", "id"]); v = x.pivot_table(index="d", columns="id", values="h", aggfunc="sum"); cal = pd.date_range(v.index[0], v.index[-1]); v = v.reindex(cal)
    tot = v.sum(1); med = tot.rolling(29, center=True, min_periods=10).median(); low = tot < .6 * med
    print(n, v.shape, v.index[0].date(), v.index[-1].date(), "dup", int(x.duplicated(["d", "id"]).sum())); y = v.index.year
    print(" ids with views ", {int(k): int((v[y == k].sum() > 0).sum()) for k in sorted(set(y))}); print(" low days       ", {int(k): int(low[y == k].sum()) for k in sorted(set(y))}); print(" median day     ", {int(k): int(tot[y == k].median()) for k in sorted(set(y))})
    f = v.notna().idxmax(); print(" first seen by year", f.dt.year.value_counts().sort_index().to_dict())
