"""Are the Kaggle daily files good enough to repair the panel? Against the exchange's own summaries (2020-01 to 2023-01), against Yahoo's current file for 15 names the panel has, and by year."""
import pathlib, numpy as np, pandas as pd
D = pathlib.Path("scripts/research/round22/idx_dead/data"); W = "scripts/research/round14/w1_idx_bear/cache/"
n = pd.read_parquet(D / "need.parquet"); q = []
for f in sorted((D / "kaggle_daily").glob("*.csv")): a = pd.read_csv(f, parse_dates=["timestamp"]).rename(columns={"timestamp": "day"}); a["code"] = f.stem; q.append(a)
k = pd.concat(q, ignore_index=True); k["day"] = k.day.dt.normalize(); dup = k.duplicated(["day", "code"]).sum(); k = k.drop_duplicates(["day", "code"]); k.to_parquet(D / "kaggle.parquet", index=False)
print("names", k.code.nunique(), "rows", len(k), "double days", dup, "from", k.day.min().date(), "to", k.day.max().date())
o = pd.read_parquet(D / "official.parquet", columns=["date", "code", "prev", "close", "volume", "high", "low"]).rename(columns={"date": "day"})
# 1. against the exchange: same close, up to one split factor
m = k.merge(o, on=["day", "code"], suffixes=("", "_x")); m = m[(m.volume_x > 0) & (m.close > 0)]; m["r"] = m.close / m.close_x; md = m.groupby("code").r.transform("median"); g = (m.r / md - 1).abs() < .005
print("days both have", len(m), "same close up to a constant", round(g.mean(), 4), "names where under 95% agree", {c: round(v, 2) for c, v in g.groupby(m.code).mean().items() if v < .95}); print("constant not 1", {c: round(v, 3) for c, v in m.groupby("code").r.median().items() if abs(v - 1) > .01})
print("volume equal", round(((m.volume / m.volume_x) - 1).abs().lt(.01).mean(), 3))
# 2. against Yahoo's own later file, before 2020
c = [x for x in k.code.unique() if x not in n.index]; y = pd.read_parquet(W + "divs.parquet", filters=[("sym", "in", ["IDX:" + x for x in c])]); y["code"] = y.sym.str[4:]; z = k[k.day < "2020-01-01"].merge(y, on=["day", "code"]); z = z[z.close_raw > 0]; z["r"] = z.close / z.close_raw; md = z.groupby("code").r.transform("median"); print("check names, before 2020, same close up to a constant:", {a: round(b, 3) for a, b in ((z.r / md - 1).abs() < .005).groupby(z.code).mean().items()})
# 3. by year, the repaired names only
k = k[k.code.isin(n.index)].sort_values(["code", "day"]); k["ret"] = k.groupby("code").close.pct_change(); k["y"] = k.day.dt.year; k["v"] = k.volume > 0; k["flat"] = (k.high == k.low) & k.v; k["oc"] = (k.open == k.close) & k.v; k["val"] = k.close * k.volume
t = k.groupby("y").agg(names=("code", "nunique"), rows=("day", "size"), traded=("v", "mean"), flat=("flat", "mean"), oc=("oc", "mean"), zero=("close", lambda s: int((s <= 0).sum())), jump=("ret", lambda s: int((s.abs() > .36).sum())), nan=("close", lambda s: int(s.isna().sum())))
t["liquid_name_days"] = k[k.val >= 1e9].groupby("y").size(); print(t.round(2).to_string())
j = k[(k.ret.abs() > .36)]; print("jumps over 36%", len(j)); print(j.assign(d=j.day.dt.strftime("%y%m%d"), ret=j.ret.round(2))[["code", "d", "ret", "close", "volume"]].head(40).to_string(index=False))
