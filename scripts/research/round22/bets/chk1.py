"""Which days exist for TruEV quotes, trades, copper by source; and Kalshi series that look like indexes of known prices."""
from truevlib import *
x = markets(); v = index(x); q = quotes_(x); print("index days", len(v), v.index[0].date(), v.index[-1].date(), "missing", [str(d.date()) for d in pd.date_range(v.index[0], v.index[-1]) if d not in v.index][:20])
print("quote rows by month", q.groupby(q.d.dt.strftime("%m")).size().to_dict(), "days", q.groupby(q.d.dt.strftime("%m")).d.nunique().to_dict())
c = pd.read_parquet(D / "data/perp_COPPERUSDT.parquet"); print("copper perp", c.columns.tolist(), c.index[0], c.index[-1], len(c)); h = pd.read_parquet(D / "data/hg_1h.parquet"); print("HG hourly", h.index[0], h.index[-1], "flat bars", h["HG=F"].diff().eq(0).mean().round(3))
s = json.load(open(D / "data/series.json")); s = s if isinstance(s, list) else s.get("series", s); print(type(s), len(s))
S = pd.DataFrame(s); print(S.columns.tolist()); k = S[S.astype(str).apply(lambda r: r.str.contains("truflation|nickel|lithium|cobalt|copper|steel|alumin|uranium|index|wheat|corn|soy|coffee|cocoa|egg|beef|freight|baltic|rent|mortgage", case=False)).any(axis=1)]; print(len(k)); print(k.astype(str).apply(lambda r: "|".join(r)[:70], axis=1).str.cat(sep="; ")[:2600])
