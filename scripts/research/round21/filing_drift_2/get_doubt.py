"""Reports (10-Q, 10-K) that say doubt about going on exists, from SEC full-text search -> data/fts/doubt_<year>.parquet. One request at a time, at most two a second (round 20's reader)."""
import sys; from pathlib import Path
H = Path(__file__).resolve().parent; sys.path.insert(0, str(H.parents[1] / "round20/us_text")); import fts
fts.D = H / "data/fts"; fts.D.mkdir(parents=True, exist_ok=True)
Q = '"raises substantial doubt" OR "raised substantial doubt" OR "substantial doubt exists" OR "raise substantial doubt about our ability" OR "raise substantial doubt about the Company\'s ability"'
for y in range(2026, 2014, -1): fts.pull("doubt", Q, "10-K,10-Q", y, y); print(y, fts.nreq, flush=True)
