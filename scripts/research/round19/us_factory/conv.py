"""FTD csv -> data/ftd.parquet (close day = trading day before settlement); Yahoo prices since 2005 -> data/yh.parquet; ticker history per issuer -> data/tk.parquet."""
import duckdb
from pathlib import Path
D = Path(__file__).parent / "data"; c = duckdb.connect(); c.execute("set memory_limit='1800MB'; set threads=2; set timezone='UTC'; set preserve_insertion_order=false")
c.execute(f"""copy (select settlement_date::date s, cusip, upper(trim(symbol)) sym, try_cast(price as float) p, try_cast(quantity as bigint) q, description de
 from read_csv('{D}/XOOMAR/sec-fails-to-deliver.csv', header=true, all_varchar=true) where try_cast(price as float)>0) to '{D}/ftd.parquet' (compression zstd)""")
print(c.execute(f"select count(*),min(s),max(s),count(distinct cusip),count(distinct s) from '{D}/ftd.parquet'").fetchone())
c.execute(f"""copy (select symbol sym, report_date::date d, open::float o, high::float h, low::float l, close::float c, volume v from '{D}/defeatbeta/data/US/stock_prices.parquet' where report_date>='2005-01-01' and close>0) to '{D}/yh.parquet' (compression zstd)""")
c.execute(f"""copy (select issuer_cik cik, upper(trim(ticker)) tk, min(knowledge_date)::date a, max(knowledge_date)::date b, count(*) n from read_parquet('{D}/ZipLime/data/pit/knowledge_year=*/*.parquet', union_by_name=true) where ticker is not null and length(ticker) between 1 and 6 group by 1,2) to '{D}/tk.parquet'""")
print(c.execute(f"select count(*),count(distinct cik),count(distinct tk) from '{D}/tk.parquet' where b>='2009-06-01'").fetchone())
# which trading day is the FTD price from?
for lag in (0,1,2):
    print(lag, c.execute(f"""with cal as (select d,row_number() over(order by d) i from (select distinct d from '{D}/yh.parquet' where sym='SPY')),
     x as (select f.p,cal.i from '{D}/ftd.parquet' f join cal on f.s=cal.d where f.sym='SPY'), y as (select y.c,cal.i from '{D}/yh.parquet' y join cal using(d) where y.sym='SPY')
     select count(*), median(abs(x.p/y.c-1)), avg((abs(x.p/y.c-1)<0.0005)::int) from x join y on y.i=x.i-{lag}""").fetchone())
print(c.execute(f"select year(s) y,count(*),count(distinct cusip),count(distinct s) from '{D}/ftd.parquet' group by 1 order by 1").fetchall())
