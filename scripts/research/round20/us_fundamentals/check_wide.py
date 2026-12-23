"""Source check of the as-filed statements: schema, rows and filing lag by filing year, items present, repeats of one period."""
import duckdb, glob, sys
from pathlib import Path
D = Path(__file__).parent / "data/wide"; f = sorted(glob.glob(str(D / f"*_{sys.argv[1] if len(sys.argv) > 1 else '*'}.parquet"))); c = duckdb.connect(); c.execute("set memory_limit='900MB'; set threads=2; set TimeZone='America/New_York'")
c.execute(f"create view w as select * from read_parquet({f!r})")
if len(sys.argv) > 2: print(" ".join(f"{a}:{b}" for a, b in c.execute("select column_name, column_type from (describe select * from w)").fetchall()))
print(c.execute("""select year(accepted_at) y, count(*) n, count(distinct accession_number) filings, count(distinct cik) ciks, median(date_diff('day',period_end,accepted_at::date)) filter (where quarters in (1,4) and accepted_at::date-period_end<200) lag,
 round(avg((total_assets is not null)::int) filter (where quarters=0),2) ta, round(avg((net_income is not null)::int) filter (where quarters in (1,4)),2) ni, round(avg((revenue is not null)::int) filter (where quarters in (1,4)),2) rev, round(avg((operating_cash_flow is not null)::int) filter (where quarters in (1,2,3,4)),2) cfo,
 round(avg((share_repurchase is not null)::int) filter (where quarters in (1,2,3,4)),2) rep, sum((accepted_at::date<period_end)::int) bad, sum((abs(date_diff('day',accepted_at::date,filed_date::date))>3)::int) fdiff from w group by 1 order by 1""").df().to_string(index=False))
