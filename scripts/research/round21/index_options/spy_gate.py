"""Does the gate found on VIX futures also pay on real SPY option quotes (DoltHub, 2019-26, never used to find it)? Sell at the bid, buy at the ask, hold to expiry, 0.65 a contract."""
from spy import *
d = pd.concat([chain(n) for n in ("spyw", "spy2a", "spy2b")]).drop_duplicates(["date", "expiration", "strike", "call_put"]); P = pd.read_parquet(H / "data/panel.parquet"); Z = states(P).ffill(limit=60)
G = pd.read_csv(H / "data/weight_published.csv", index_col=0, parse_dates=True).weight.reindex(PX.index).ffill(limit=5).shift(1)
q = d[(d.bid > 0) & (d.delta.abs() > .4)]; print("quote days by year", d.groupby(d.date.dt.year).date.nunique().to_dict()); print("half spread % of price, at the money, by year", (((q.ask - q.bid) / (q.ask + q.bid)) * 100).groupby(q.date.dt.year).median().round(2).to_dict(), "zero bids", int((d.bid <= 0).sum()), "crossed", int((d.ask < d.bid).sum()))
T, path = trades(d, PX, DIV); T["g"] = T.t.map(G); T = T.join(Z, on="t"); T.to_parquet(H / "data/spy_trades.parquet"); T["on"] = np.where(T.g > 0, "gate on", "gate off"); T["st"] = np.where(T.kv > .5, "V+", "V-"); T["st"] = T.st + np.where(T.kc > .5, "C+", "C-")
print("entry days", T.drop_duplicates("t").on.value_counts().to_dict(), T.drop_duplicates("t").st.value_counts().to_dict())
def tab(k, c): 
    g = T.groupby(["ten", "s", k])[c]; m = g.mean().unstack().round(3); return m.join((g.mean() / g.std() * np.sqrt(g.size())).unstack().round(1).add_suffix(" t"))
print("SELL, delta-hedged daily (5 bps a side on the hedge), % of the index a trade"); print(tab("on", "hedged").to_string()); print("SELL, not hedged"); print(tab("on", "plain").to_string())
print("hedged by corner of the two keys"); print(T.groupby(["ten", "s", "st"]).hedged.mean().unstack().round(3).to_string())
c = T[(T.ten == "4w") & (T.s == "straddle")]; print("4-week straddle: credit", c.credit.mean().round(2), "worst", c.hedged.min().round(2), "by year hedged", c.groupby([c.t.dt.year, "on"]).hedged.agg(["mean", "size"]).round(2).unstack().to_string()); T.groupby(["ten", "s"]).size().to_csv(H / "data/trials_spy.csv")
