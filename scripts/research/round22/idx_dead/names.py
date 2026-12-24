"""Every code in the exchange's own daily summaries, 2020 on: first and last day listed, last day traded, last price. Writes data/names.parquet and prints coverage by year."""
import glob, pandas as pd, numpy as np, pyarrow.parquet as pq
R = "scripts/research/round18/idx_new/cache/"; fs = sorted(glob.glob(R + "ss_2*.parquet")) + ["data/cache/brief/idx_official.parquet"]
print(len(fs), fs[0][-14:], fs[-2][-14:]); print(pq.read_schema(fs[0]).names); print(pq.read_schema(fs[-1]).names)
c = ["date", "code", "prev", "open", "high", "low", "close", "volume", "value", "listed"]
x = pd.concat([pd.read_parquet(f, columns=c) for f in fs]); x["date"] = pd.to_datetime(x.date).astype("datetime64[ns]"); x["code"] = x.code.astype(str); x = x.drop_duplicates(["date", "code"], keep="last"); x.to_parquet("scripts/research/round22/idx_dead/data/official.parquet", index=False)
d = x.groupby("date").agg(n=("code", "size"), tr=("volume", lambda v: (v > 0).sum())); print("sessions a year", d.groupby(d.index.year).size().to_dict()); print("fewest rows a day by year", d.n.groupby(d.index.year).min().to_dict(), "most", d.n.groupby(d.index.year).max().to_dict()); g = d.index.to_series().diff().dt.days; print("gaps over 6 days", {str(k.date()): int(v) for k, v in g[g > 6].items()})
t = x[x.volume > 0].groupby("code").agg(ft=("date", "min"), lt=("date", "max")); o = x.sort_values("date").groupby("code").agg(first=("date", "min"), last=("date", "max"), days=("date", "size"), px=("close", "last"), listed=("listed", "last")).join(t); o.to_parquet("scripts/research/round22/idx_dead/data/names.parquet")
end = x.date.max(); o = o[o.index.str.fullmatch("[A-Z]{4}")]; print("4-letter codes", len(o), "end", end.date()); gone = o[o["last"] < end]; print("left the files:", gone["last"].dt.year.value_counts().sort_index().to_dict())
s = o[(o["last"] == end) & (o["lt"] < end - pd.Timedelta(days=90))]; print("still listed, no trade in 90 days", len(s), s["lt"].dt.year.value_counts().sort_index().to_dict(), "never traded", int(o["lt"].isna().sum()))
hol = {}
for k, q in x[x.code.str.fullmatch("[A-Z]{4}")].groupby("code"): n = (d.index >= q.date.min()) & (d.index <= q.date.max()); m = n.sum() - len(q); hol[k] = m
h = pd.Series(hol); print("codes with holes inside their life", int((h > 0).sum()), "rows missing", int(h.sum()), "of", len(x)); print(h[h > 5].to_dict())
print(gone.sort_values("last")["last"].dt.strftime("%y%m%d").to_dict())
