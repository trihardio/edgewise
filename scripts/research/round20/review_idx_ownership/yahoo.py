import pandas as pd
from panel import RES, D
W = RES / "round14/w1_idx_bear/cache"; f = [("day", ">=", pd.Timestamp("2009-01-01")), ("day", "<=", pd.Timestamp("2021-02-15"))]
a = pd.read_parquet(W / "panel.parquet", filters=f); d = pd.read_parquet(W / "divs.parquet", filters=f)
a = a.merge(d, on=["day", "sym"]).drop_duplicates(["day", "sym"]); k = a.close_raw / a.close; a["code"] = a.sym.str.replace("IDX:", "").str.replace(".JK", ""); a["day"] = a.day.astype("datetime64[ns]")
for c in ("open", "high", "low"): a[c] *= k
a["close"] = a.close_raw; a["value"] = (a.high + a.low + a.close) / 3 * a.volume
a = a[a.code.str.len() == 4]; P = {c: a.pivot(index="day", columns="code", values=c) for c in ("open", "high", "low", "close", "volume", "value", "dividend")}
n = (P["volume"] > 0).sum(axis=1); keep = n[n >= 30].index; print("days dropped", len(n) - len(keep)); P = {c: v.loc[keep] for c, v in P.items()}
P["dps"] = P.pop("dividend"); P["prev"] = P["close"].ffill().shift(1); z = P["close"] * float("nan"); P["bid_vol"] = P["offer_vol"] = P["listed"] = z
pd.to_pickle(P, D / "yahoo.pkl"); print(P["close"].shape)
