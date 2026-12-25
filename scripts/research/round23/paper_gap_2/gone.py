"""Coins that stopped trading in December 2026 and what they did in their last days."""
import env, pandas as pd
O = env.HERE.parents[1] / "round22/paper_gap/data"; K = pd.read_parquet(O / "days.parquet"); info = env.get("https://fapi.binance.com/fapi/v1/exchangeInfo")["symbols"]; st = {s["symbol"]: s["status"] for s in info}
c = K.pivot(index="t", columns="sym", values="close"); c.index = pd.to_datetime(c.index, unit="ms"); q = K.pivot(index="t", columns="sym", values="qv"); q.index = c.index
last = c.apply(lambda s: s.last_valid_index()); g = last[last < "2026-12-23"]; print(len(c.columns), "coins; not trading now:", sum(st.get(s) != "TRADING" for s in c), "; last bar in December:", (g >= "2026-12-01").sum())
v = q.gt(0); lv = q.where(v).apply(lambda s: s.last_valid_index()); g = lv[(lv >= "2026-12-01") & (lv < "2026-12-23")]
r = c.pct_change(fill_method=None) * 100
for s in g.sort_values().index: print(s, st.get(s), g[s].date(), "med $M/day %.1f" % (q[s]["2026-11-01":].median() / 1e6), "last 6 days %", r[s][:g[s]].tail(6).round(0).tolist())
z = r.loc["2026-12-15":"2026-12-17"].sum().sort_values(); print("fell most 15 to 17 December:", {k: (round(x), st.get(k)) for k, x in z.head(12).items()})
ml = pd.read_parquet(env.ROOT / "data/cache/ml_crypto/days.parquet", columns=["sym", "day"]); m = ml.groupby("sym").day.max(); print("ML store: coins", len(m), "ending before 23 Dec", (m < "2026-12-23").sum())
W = pd.read_parquet(env.HERE / "data/dec_ml_picker.parquet"); print("held 15-17 Dec, biggest longs", {str(d.date()): W.loc[d].nlargest(6).round(3).to_dict() for d in W.index[14:17]})
