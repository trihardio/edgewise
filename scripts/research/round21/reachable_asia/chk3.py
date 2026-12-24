import duckdb
q = duckdb.connect(); q.execute("set memory_limit='700MB'"); T = "read_parquet('data/sg/*.parquet')"
print(q.sql(f"select left(date,4) as y, mkt, cur, count(*) as n, count(distinct code) as c, avg((vol>0)::int) as t, avg((bid>0 and ask>0)::int) as b from {T} where date < '2001-06-01' group by 1,2,3 having count(*) > 9000 order by 1,4 desc").df().round(2).to_string(index=False))
print(q.sql(f"select date, name, rem, cur, high, low, \"last\" as la, vol, bid, ask, mkt, \"open\" as op, value, code from {T} where date in ('1999-06-15','2000-08-15','2001-03-15') and name like '%DBS%' or (date='1999-06-15' and name like 'S%PRESS%') order by date").df().head(12).to_string(index=False))
