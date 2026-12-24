"""Is the acceptance time New York time? EDGAR takes filings 6:00-22:00 New York and stamps the next business day on anything after 17:30. A clock that is 4-5 hours off moves both limits."""
from early import *
z, nm = base(); j = z["j"]; c = duckdb.connect(); c.execute("set memory_limit='700MB'; set threads=2; set TimeZone='America/New_York'"); c.register("cc", pd.DataFrame({"cik": ciks[np.unique(j)].astype(str)}))
print(c.execute(f"describe select accepted_at, filed_date from read_parquet('{UF}/data/wide/*.parquet')").df()[["column_name", "column_type"]].values.tolist())
q = c.execute(f"""select accession_number an, min(accepted_at)::timestamp et, min(filed_date::date) fd from read_parquet('{UF}/data/wide/*.parquet') join cc using(cik) where form in ('10-K','10-Q') and filed_date>='2014-01-01' group by 1""").df()
t = pd.to_datetime(q.et); q["m"] = t.dt.hour * 60 + t.dt.minute; q["next"] = pd.to_datetime(q.fd).dt.date > t.dt.date; q["y"] = pd.to_datetime(q.fd).dt.year; q["prev"] = pd.to_datetime(q.fd).dt.date < t.dt.date
for y, g in q.groupby("y"):
    n = lambda a, b: f"{g.next[(g.m >= a) & (g.m < b)].mean():.2f}({((g.m >= a) & (g.m < b)).sum()})"
    print(y, len(g), "hours", int(g.m.quantile(.001)) // 60, int(g.m.max()) // 60, "next day if 11-12:25", n(660, 745), "12:35-13:25", n(755, 805), "13:35-16", n(815, 960), "16-17:25", n(960, 1045), "17:35-22", n(1055, 1330), "filed before accepted", round(g.prev.mean(), 3))
print("busiest hours", q.m.floordiv(60).value_counts(normalize=True).head(6).round(3).to_dict())
