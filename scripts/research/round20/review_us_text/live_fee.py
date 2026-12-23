"""Real IBKR fee on 2026-12-23 of names with an in-force filing, and the acceptance-time check."""
from book import *
q = [l.rstrip("\n").split("|") for l in open(Path(__file__).parents[1] / "us_text/data/borrow/usa_2026-12-23.txt", encoding="utf-8", errors="replace") if not l.startswith("#")]
f = {a[0].replace(" ", "").replace(".", ""): (float(a[6]), a[7]) for a in q if a[1] == "USD" and a[6] not in ("", "NA")}
TY = ["8-K " + x for x in ("2.01+5.02", "3.02+5.02", "2.01+5.03", "2.01+3.02", "3.02+1.01 not 2.03", "2.01+3.03", "5.01", "1.01+5.01", "3.02+7.01", "2.03+5.02", "3.03+7.01")] + ["form D"]
e = pd.read_parquet(HH / "ev.parquet"); e = e[e.ty.isin(TY) & (e.since > 21)]; m = pd.read_parquet(HH / "meas2.parquet"); m = m[(SRC[m.i] == 1) & (LAST[m.i] >= T - 3)]
for back in (63, 252):
    x = e[e.k >= T - back][["i", "k"]].drop_duplicates().merge(m, on=["i", "k"]); x = x.sort_values("k").drop_duplicates("i", keep="last"); s = [str(a).replace("-", "") for a in z["YS"][x.i]]; x["real"] = [f.get(a, (np.nan,))[0] for a in s]; x["av"] = [f.get(a, (0, "0"))[1] for a in s]
    for nm, g in (("lab fee < 3%", x[x.fee_lab < 3]), ("dropped by the lab", x[x.fee_lab >= 3])): print(back, nm, len(g), "not listed", g.real.isna().sum(), "real mean", round(g.real.mean(), 2), "charged", round(g.fee_lab.mean(), 2), "median", round(g.real.median(), 2), "over 3%", round((g.real > 3).mean(), 2), "over 20%", round((g.real > 20).mean(), 2), "no shares", (g.av == "0").sum())
k = duckdb.sql(f"""with a as (select an, et from '{Path(__file__).parents[1]}/us_text/data/k8.parquet'), b as (select an, acc from '{U}/idx.parquet' where form='8-K') select a.et, b.acc, a.an from a join b using(an)""").df()
k["acc"] = pd.to_datetime(k.acc, utc=True); u = k.acc.dt.tz_convert("America/New_York").dt.tz_localize(None); n = k.acc.dt.tz_localize(None); d1 = (k.et - u).dt.total_seconds() / 60; d2 = (k.et - n).dt.total_seconds() / 60
print("joined", len(k), "same if Z is UTC", (d1.abs() < 2).mean().round(3), "same if Z is New York", (d2.abs() < 2).mean().round(3)); y = k.et.dt.year; print(pd.DataFrame(dict(utc=(d1.abs() < 2), ny=(d2.abs() < 2))).groupby(y).mean().round(2).T.to_string())
