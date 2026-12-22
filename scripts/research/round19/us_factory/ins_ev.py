"""Open-market insider buys and sells from the point-in-time Form 4 table -> data/buys.parquet (one row per filing), data/agg.parquet (market-wide daily counts)."""
import duckdb
from pathlib import Path
D = Path(__file__).parent / "data"; c = duckdb.connect(); c.execute("set memory_limit='1500MB'; set threads=2; set timezone='UTC'")
src = f"read_parquet('{D}/ZipLime/data/pit/knowledge_year=*/*.parquet', union_by_name=true)"
# originals only: an amendment repeats a trade already known
c.execute(f"""create table t as select accession_number acc, issuer_cik cik, upper(trim(ticker)) tk, insider_cik ins, knowledge_date kd, event_date ed, transaction_code code, shares sh, price px,
 shares_owned_after own, is_director dir, is_officer off, is_ten_percent_owner ten, primary_role role, is_10b5_1 plan
 from {src} where transaction_code in ('P','S') and not is_derivative and amendment_status='original' and shares>0""")
print(c.execute("select code,count(*),min(kd),max(kd),count(distinct cik) from t group by 1").fetchall())
c.execute(f"""copy (select acc,any_value(cik) cik,any_value(tk) tk,any_value(ins) ins,min(kd) kd,min(ed) ed0,max(ed) ed1,sum(sh) sh,sum(sh*px)/nullif(sum(case when px>0 then sh end),0) px,sum(sh*px) val,max(own) own,
 bool_or(dir) dir,bool_or(off) off,bool_or(ten) ten,any_value(role) role,bool_or(plan) plan from t where code='P' group by acc) to '{D}/buys.parquet'""")
c.execute(f"""copy (select kd::date d, code, count(distinct acc) n, count(distinct cik) firms, count(distinct case when off then cik end) offirms, sum(sh*px) val from t where px>0 group by 1,2) to '{D}/agg.parquet'""")
print(c.execute(f"select year(kd) y,count(*),count(distinct cik),median(val) from '{D}/buys.parquet' group by 1 order by 1").fetchall())
