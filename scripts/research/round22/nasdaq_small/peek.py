import duckdb
b="scripts/research/"
for f in ["round20/us_text/data/k8.parquet","round20/us_text/data/k8/filings_part-00026.parquet","round19/us_factory/data/forms.parquet","round19/us_factory/data/idx.parquet","round19/us_factory/data/ipo.parquet","round19/us_factory/data/cat.parquet","round20/us_text/data/auditor_events.parquet","round20/us_text/data/docs.parquet","round19/us_factory/data/defeatbeta/data/US/stock_split_events.parquet","round19/us_factory/data/defeatbeta/data/US/stock_profile.parquet"]:
    try:
        f=b+f; r=duckdb.execute(f"select * from '{f}' limit 2").df(); n=duckdb.execute(f"select count(*) from '{f}'").fetchone()[0]
        print('#',f.split('/')[-1],n,', '.join(f"{c}={str(r[c].iloc[0])[:16]}" for c in r.columns)[:720])
    except Exception as e: print(f,str(e)[:100])
