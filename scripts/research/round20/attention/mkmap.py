"""wd_idx.csv -> data/map_idx_id.csv, map_idx_en.csv (id = IDX ticker, title = article)"""
from pathlib import Path
import pandas as pd
D = Path(__file__).parent / "data"; r = pd.read_csv(D / "wd_idx.csv", keep_default_na=False); r["t"] = r.t.str.strip().str.upper()
for c in ("id", "en"):
    x = r[(r.t.str.len() == 4) & (r[c] != "")][["t", c]].drop_duplicates(); x.columns = ["id", "title"]; x.to_csv(D / f"map_idx_{c}.csv", index=False); print(c, x.id.nunique(), len(x), x.head(4).values.tolist())
