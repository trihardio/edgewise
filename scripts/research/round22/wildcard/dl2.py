"""13F ownership by ticker and day of knowledge (Hugging Face, ZipLime, open licence), through the shared one-at-a-time downloader."""
import sys
from pathlib import Path
H = Path(__file__).resolve().parent; sys.path.insert(0, str(H.parents[1] / "round20"))
from net import get
for y in range(2013, 2027):
    for k in ("features", "managers"): get(f"https://huggingface.co/datasets/ZipLime/institutional-portfolio-13f/resolve/main/data/{k}/knowledge_year={y}/part-0000.parquet", H / f"data/f13/{k}_{y}.parquet"); print(k, y, flush=True)
import duckdb
print(duckdb.sql(f"describe select * from '{H}/data/f13/features_2024.parquet'").df()[["column_name", "column_type"]].to_string()); print(duckdb.sql(f"select * from '{H}/data/f13/features_2024.parquet' where ticker='MDB' order by knowledge_date limit 4").df().T.to_string())
