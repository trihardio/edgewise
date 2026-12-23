from core import *
t = pd.read_csv(D / "trades.csv", parse_dates=["buy", "sell"]); lab = D.parents[1] / "idx_ownership/data"
LV, LC, LQ, LA = (pd.read_parquet(lab / f"p_{k}.parquet") for k in ("value", "close", "volume", "adj"))
for x in (LV, LC, LQ, LA): x.columns = [c.replace("IDX:", "") for c in x.columns]
for c, y in (("BULL", "2026-01"), ("BIPI", "2026-04"), ("BUMI", "2026-01"), ("BRMS", "2025-01"), ("KAYU", "2023-10")):
    r = t[(t.code == c) & (t.buy.dt.strftime("%Y-%m") == y)].iloc[0]
    for d in (r.buy, r.sell): print(c, d.date(), "close", P["close"].at[d, c], "low/high", P["low"].at[d, c], P["high"].at[d, c], "avg mine %.1f" % VW.at[d, c], "| lab close", LC.at[d, c], "avg %.1f" % (LV.at[d, c] / LQ.at[d, c]), "adj %.4f" % LA.at[d, c], "val mine %.4g lab %.4g" % (P["value"].at[d, c], LV.at[d, c]))
bad = (VW > P["high"] * 1.005) | (VW < P["low"] * .995); b = bad & TR; print("day average outside the day's range, by year", b.sum(axis=1).groupby(b.index.year).sum().to_dict(), "of", TR.sum().sum())
d = LV.reindex_like(P["value"]) / P["value"]; print("lab value / raw value", d.stack().describe().round(3).to_dict())
