import duckdb
b="scripts/research/round19/us_factory/data/"
r=duckdb.execute(f"select form, count(*) n, count(distinct cik) c, min(fd) a, max(fd) b from '{b}idx.parquet' where form not in ('4','3','5','4/A','3/A','5/A') group by 1 having n>=150 order by n desc").fetchall()
print('; '.join(f"{x[0]} {x[1]}" for x in r))
r=duckdb.execute(f"select substr(cast(fd as varchar),1,4) y, count(*) from '{b}idx.parquet' where form='CERTNAS' group by 1 order by 1").fetchall(); print(r)
print(duckdb.execute(f"select * from '{b}tk.parquet' limit 3").fetchall(), duckdb.execute(f"describe select * from '{b}yh.parquet'").fetchall())
print(duckdb.execute(f"select max(fd), max(acc) from '{b}idx.parquet'").fetchall(), duckdb.execute("select max(fd),max(et) from 'scripts/research/round20/us_text/data/k8.parquet'").fetchall())
