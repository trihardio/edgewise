"""Download list six (17:25): the rest of the days with 20 candidates a side (re-rank test, 09:20-10:31) alternating with nights of 20 candidates (15:50 test, 15:40-16:00). Same shuffled day order as from the start."""
import glob, numpy as np, pandas as pd
from pathlib import Path
D = Path(__file__).resolve().parent / "data"; k0 = int((D / "k0.txt").read_text()); done = pd.concat([pd.read_parquet(f, columns=["d", "ls"]).drop_duplicates() for f in glob.glob(str(D / "min/part_*.parquet"))]).drop_duplicates().assign(x=1)
a = pd.read_parquet(D / "picks_all.parquet"); a = a[a.tag.str.contains("U|V") & ((a.k - k0) % 5 == 0)].merge(done, on=["d", "ls"], how="left"); a = a[a.x.isna()]; b = pd.read_parquet(D / "picks5.parquet")
a["g"], b["g"] = a.k.rank(method="dense") * 2, b.k.rank(method="dense") * 2 + 1; a["dir"], b["dir"] = "min", "min5"; a["a"], a["b"], b["a"], b["b"] = 560, 631, 940, 960
q = pd.concat([a, b])[["d", "ls", "a", "b", "dir", "g"]].sort_values(["g", "ls"]); q.to_parquet(D / "picks6.parquet"); print(len(a), a.k.nunique(), len(b), b.k.nunique())
