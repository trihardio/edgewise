"""Night candidates for the 15:50 test, fixed 2026-12-24 before download: the 20 highest `gn` at $50m+ on random days from the same shuffled list, 15:40-16:00 bars only."""
import numpy as np, pandas as pd
from pathlib import Path
D = Path(__file__).resolve().parent / "data"; o = pd.read_parquet(D / "night.parquet", columns=["sym", "d", "gn", "adv"], filters=[("d", ">=", pd.Timestamp(2017, 1, 1)), ("adv", ">=", 5e7)]).reset_index(drop=True)
# a row of the panel is the night BEFORE d: the buy happens at the close of the session before d
days = np.sort(o.d.unique()); pv = dict(zip(days[1:], days[:-1])); o["b"] = o.d.map(pv); o = o[o.b.notna()]; k = pd.read_parquet(D / "picks.parquet").drop_duplicates("d").set_index("d").k; o = o[o.d.isin(k.index)]; o["k"] = o.d.map(k)
o = o[o.groupby("d").gn.rank(method="first", ascending=False) <= 20]; o["ls"] = o.sym.str.replace("-", ".", regex=False); lse = set(pd.read_parquet(D / "pairs.parquet", columns=["symbol"]).symbol); o = o[o.ls.isin(lse)].sort_values(["k", "sym"]); o["night"] = o.d; o["d"] = o.b; o[["d", "night", "sym", "ls", "k"]].to_parquet(D / "picks5.parquet"); print(len(o), o.k.nunique())
