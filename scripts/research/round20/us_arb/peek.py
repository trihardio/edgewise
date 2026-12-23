import duckdb,sys
c=duckdb.connect(); c.execute("set memory_limit='600MB'; set threads=2")
B='scripts/research/'
for x in sys.argv[1:]:
    f=B+x
    print('##',x,c.execute(f"select count(*) from '{f}'").fetchone())
    print(c.execute(f"select * from '{f}' limit 3").df().to_string()[:800])
