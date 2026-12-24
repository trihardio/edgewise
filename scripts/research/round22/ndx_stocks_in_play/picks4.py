"""Fresh stock-days for H1 (earnings gaps) and H2 (gaps without a filing), mixed one to one with what is left of the third list. 09:20-10:31 only; the close is in the daily bars."""
import glob, numpy as np, pandas as pd
from pathlib import Path
D = Path(__file__).resolve().parent / "data"; done = pd.concat([pd.read_parquet(f, columns=["d", "ls"]).drop_duplicates() for f in glob.glob(str(D / "min/part_*.parquet"))]).drop_duplicates(); done["x"] = 1
o = pd.read_parquet(D / "pred2.parquet", columns=["sym", "d", "adv", "ga", "er", "k8"], filters=[("d", ">=", pd.Timestamp(2017, 1, 1)), ("adv", ">=", 5e7)]).reset_index(drop=True); o = o[o.ga.abs() >= 1]; o["ls"] = o.sym.str.replace("-", ".", regex=False); lse = set(pd.read_parquet(D / "pairs.parquet", columns=["symbol"]).symbol)
o = o[o.ls.isin(lse)].merge(done, on=["d", "ls"], how="left"); o = o[o.x.isna()]; E = o[o.er].sample(frac=1, random_state=1).assign(tag="E"); N = o[(o.k8 == 0) & ~o.er]; N = N[N.groupby("d").sym.transform("size") <= 40].sample(frac=1, random_state=2).assign(tag="N"); print("earnings", len(E), "no filing", len(N))
n = 3500; E, N = E.head(n).reset_index(drop=True), N.head(n).reset_index(drop=True); E["s"], N["s"] = np.arange(n if len(E) >= n else len(E)) * 4 + 1, np.arange(len(N)) * 4 + 3
w = pd.read_parquet(D / "picks3.parquet").merge(done, on=["d", "ls"], how="left"); w = w[w.x.isna()].reset_index(drop=True); w["s"] = np.arange(len(w)) * 2; print("third list left", len(w), "first day no", w.k.min())
q = pd.concat([w.assign(full=False)[["d", "sym", "ls", "tag", "full", "s"]], *[z.assign(full=False)[["d", "sym", "ls", "tag", "full", "s"]] for z in (E, N)]]).sort_values("s").drop_duplicates(["d", "ls"]); q.to_parquet(D / "picks4.parquet"); print(len(q), E.groupby(E.d.dt.year).size().to_dict())
