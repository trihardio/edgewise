import duckdb
from pathlib import Path
U = Path(__file__).resolve().parents[2] / "round19/us_factory/data"
print(duckdb.sql(f"select * from '{U}/XOOMAR/sec-fails-to-deliver.csv' limit 3").df().to_string())
print(duckdb.sql(f"describe select * from '{U}/XOOMAR/sec-fails-to-deliver.csv'").df()[["column_name","column_type"]].to_string())
import glob
print(duckdb.sql(f"describe select * from '{sorted(glob.glob(str(U/'ZipLime/data/pit/insider_trading.delta/*.parquet')))[0]}'").df()[["column_name","column_type"]].T.to_string()[:1500])
