import duckdb
q = duckdb.connect(); q.execute("set memory_limit='900MB'"); T = "read_parquet('data/sg/*.parquet')"
print(q.sql(f"select left(date,4) as y, count(distinct date) as ndays, count(distinct code) as codes, count(*) as n, round(100*avg((vol>0)::int),1) traded, round(100*avg((bid>0 and ask>0)::int),1) twosided, sum((ask<bid and ask>0)::int) crossed, sum((last<=0)::int) zero from {T} group by 1 order by 1").df().to_string(index=False))
print(q.sql(f"select mkt, count(*) as n, min(date) as a, max(date) as b, count(distinct code) as c from {T} group by 1 order by 2 desc limit 14").df().to_string(index=False))
print(q.sql(f"select rem, count(*) as n from {T} group by 1 order by 2 desc limit 24").df().T.to_string())
print("dup", q.sql(f"select count(*) from (select date, code from {T} group by 1,2 having count(*)>1)").fetchall())
