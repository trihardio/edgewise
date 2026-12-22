"""Own IPO list and raw prices for the lock-up rule, from the filing index, Form 4 tickers, Yahoo and fails-to-deliver files."""
import duckdb
from pathlib import Path
R = Path(__file__).parent; L = R.parent / "us_factory" / "data"; O = R / "data"
c = duckdb.connect(); c.execute("set memory_limit='1200MB'; set threads=2")
c.execute(f"""create table ipo as with f as (select cik, form, fd::date d from '{L}/idx.parquet' union all select cik, form, fd::date from '{L}/cat.parquet'),
 a as (select cik, min(d) s from f where form in ('S-1','F-1','S-11','S-1/A','F-1/A','S-11/A') and form not like '%/A' group by 1),
 b as (select cik, min(d) d from f where form='424B4' group by 1)
 select b.cik, a.s, b.d from b join a using(cik) where b.d between a.s+10 and a.s+600""")
print(c.execute(f"select substr(fd,1,4) y, sum((form='424B4')::int), sum((form='S-1')::int) from '{L}/cat.parquet' group by 1 order by 1").fetchall())
print("ipo candidates", c.execute("select count(*), min(d), max(d) from ipo").fetchone())
print(c.execute("select year(d), count(*) from ipo group by 1 order by 1").fetchall())
# every ticker the issuer ever reported on Form 4
g = f"read_parquet(['{L}/ZipLime/data/pit/*/*.parquet'], union_by_name=true, hive_partitioning=false)"
c.execute(f"""create table tk as select issuer_cik cik, upper(trim(ticker)) tk, min(event_date) a, max(event_date) b, count(*) n
 from {g} where ticker is not null and lpad(issuer_cik,10,'0') in (select cik from ipo) group by 1,2""")
c.execute("update tk set cik=lpad(cik,10,'0')")
print("with ticker", c.execute("select count(distinct cik) from tk").fetchone())
c.execute(f"copy ipo to '{O}/ipo.parquet'"); c.execute(f"copy tk to '{O}/tk.parquet'")
# first-print test: Yahoo series that starts within 6 sessions (9 days) of the 424B4
c.execute(f"create table y0 as select sym, min(d) f, max(d) l from '{L}/yh.parquet' where sym in (select distinct tk from tk) group by 1")
c.execute(f"""create table f0 as select sym, cusip, min(s) f, max(s) l, count(*) n from '{L}/ftd.parquet' where sym in (select distinct tk from tk) and p>0 group by 1,2""")
c.execute("""create table m as select i.cik, i.d, i.s, t.tk, y.f yf, y.l yl from ipo i join tk t using(cik) join y0 y on y.sym=t.tk where y.f between i.d-3 and i.d+9""")
c.execute("""create table mf as select i.cik, i.d, i.s, t.tk, f.cusip, f.f ff, f.l fl, f.n from ipo i join tk t using(cik) join f0 f on f.sym=t.tk where f.f between i.d-3 and i.d+20""")
print("yahoo matched", c.execute("select count(distinct cik) from m").fetchone(), "ftd matched", c.execute("select count(distinct cik) from mf").fetchone(),
 "either", c.execute("select count(distinct cik) from (select cik from m union select cik from mf)").fetchone())
c.execute(f"copy m to '{O}/m_yh.parquet'"); c.execute(f"copy mf to '{O}/m_ftd.parquet'")
c.execute(f"copy (select y.* from '{L}/yh.parquet' y where sym in (select tk from m)) to '{O}/yh.parquet'")
c.execute(f"copy (select f.* from '{L}/ftd.parquet' f where cusip in (select cusip from mf) and p>0) to '{O}/ftd.parquet'")
