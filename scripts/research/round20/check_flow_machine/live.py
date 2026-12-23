"""Missing values in the live caches (read only): share of coin-days without a value, for the coins the books read."""
import pandas as pd
R = "./data/cache/"
m = pd.read_parquet(R + "flow_v2/metrics.parquet"); t = pd.read_parquet(R + "flow_machine/ttp.parquet")
print("metrics", m.day.min().date(), m.day.max().date(), len(m), "source", m.src.value_counts().to_dict())
print("missing share", m[["oi", "oiv", "ls", "tta"]].isna().mean().round(4).to_dict(), "| zeros", int((m[["oi", "oiv", "ls", "tta"]] == 0).sum().sum()))
print("by coin, all missing:", m[m.ls.isna()].groupby("sym").size().sort_values(ascending=False).head(12).to_dict())
print("ttp", t.day.min().date(), t.day.max().date(), len(t), "missing", round(float(t.ttp.isna().mean()), 4), t[t.ttp.isna()].groupby("sym").size().sort_values(ascending=False).head(8).to_dict())
last = m[m.day == m.day.max()]; print("last day coins", len(last), "missing", int(last.ls.isna().sum()))
