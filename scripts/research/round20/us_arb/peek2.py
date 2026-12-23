import duckdb
c=duckdb.connect(); c.execute("set memory_limit='600MB'; set threads=2"); B='scripts/research/round19/us_factory/data/'
print(c.execute(f"select form,count(*) n,count(distinct cik) c,min(fd) a,max(fd) b from '{B}cat.parquet' where form in ('DEFM14A','PREM14A','SC TO-T','SC 14D9','SC TO-I','SC 13E3','425','DEFA14A','SC TO-C','N-8F','N-2','DEFM14C','15-12G','15-12B','25-NSE','25','SC TO-T/A','8-K','S-4','424B4','SC TO-I/A','N-14') group by 1 order by 2 desc").df().to_string())
print(c.execute(f"select count(distinct cik) from '{B}cat.parquet'").fetchone(), c.execute(f"select count(distinct cik), min(fd),max(fd) from '{B}idx.parquet'").fetchone())
print(c.execute(f"select sic, count(distinct cik) n from '{B}idx.parquet' where sic in ('6770') group by 1").df())
print(c.execute(f"select count(distinct cusip), count(*) from '{B}ftd.parquet' where de like '%ACQ%'").fetchone(), c.execute(f"select count(distinct sym),min(d),max(d) from '{B}yh.parquet'").fetchone())
print(c.execute(f"select year(s) y,count(distinct s) d,count(distinct cusip) c,count(*) n from '{B}ftd.parquet' group by 1 order by 1").df().T.to_string())
