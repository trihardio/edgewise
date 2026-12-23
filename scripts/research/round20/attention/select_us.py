"""Issuers that were ever tradable here (over $5, over $1bn, over $5m a day, for 120 days since mid 2015) and are not downloaded yet -> data/map_us_top.csv, biggest first"""
from us_lib import *
u = universe(); u[:days.searchsorted(pd.Timestamp("2015-06-01"))] = False; n = u.sum(0); mc = np.array(ld("MC")); top = np.nan_to_num(np.nanmax(np.where(u, mc, np.nan), 0)); m = pd.read_csv(ME / "data/map_us.csv")
have = set(pd.concat([pd.read_parquet(p, columns=["id"]) for p in (ME / "data/wiki_us").glob("*.parquet")]).id.astype(int)); t = pd.DataFrame(dict(j=cols.j, n=n, top=top)); t = t[(t.n >= 120) & ~t.j.isin(have)].sort_values("top", ascending=False)
m = m.merge(t, on="j").sort_values("top", ascending=False).drop_duplicates("j"); m.to_csv(ME / "data/map_us_top.csv", index=False); print("ever tradable", int((n >= 120).sum()), "have", len(have), "to fetch", len(m)); print(m.head(3))
