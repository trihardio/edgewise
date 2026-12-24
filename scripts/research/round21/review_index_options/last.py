"""Corrected returns file (sector returns with dividends) and the last numbers."""
from rebuild import *
W, r = pd.read_pickle(D / "main.pkl"); Z = pd.read_pickle(D / "rebuild.pkl"); fut, idx, close = Z["fut"], Z["idx"], Z["close"]
rf = (close["^IRX"].reindex(idx).ffill().shift(1) / 100 / 252)["2010":]
r.rename("ret").rename_axis("date").to_csv(HERE / "returns_calm_not_asleep_corrected.csv")
W.clip(lower=0).round(1)["2010":].rename("weight").rename_axis("date").to_csv(HERE / "weight_corrected.csv")
for z in (.25, .5):
    x, h = book(W, fut, close, size=z); print("size", z, stats(x), "exS", exs(x, rf), "2019+", stats(x["2019":])["cagr"], "worst days", x.nsmallest(3).round(4).to_dict(), "max SVXY", h.max(), "2x", stats(book(W, fut, close, size=z, cost=.001)[0])["cagr"]); print(years(x))
print("without 2012 and 2023", stats(r[~r.index.year.isin([2012, 2023])])); print("bills", stats(rf + 0)["cagr"])
f = float(fut["2018-02-05"]); print("5 Feb 2018 VIX futures", f, "hit at full weight, -0.5x fund: size .25", -.5 * f * .5, "size .5", -.5 * f)
print("highest weight ever", W["2010":].max(), "weight now", W.tail(4).round(2).to_dict()); sv = close["SVXY"].reindex(idx).pct_change(fill_method=None)["2018-03-01":]; print("SVXY worst since -0.5x", sv.nsmallest(3).round(3).to_dict())
