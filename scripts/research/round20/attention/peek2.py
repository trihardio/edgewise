import duckdb
D="scripts/research/round19/us_factory/data/"
for f in ("ev","ev1","forms","fe","agg"):
    print(f, duckdb.sql(f"select count(*) n from '{D}{f}.parquet'").fetchall(), duckdb.sql(f"describe select * from '{D}{f}.parquet'").df()[["column_name","column_type"]].values.tolist()); print(duckdb.sql(f"select * from '{D}{f}.parquet' limit 3").df().to_string()[:600])
