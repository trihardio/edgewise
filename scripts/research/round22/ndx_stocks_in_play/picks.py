"""Which stock-days get minutes: only facts known at the 09:30 print. -> data/picks.parquet, in download order."""
import numpy as np, pandas as pd
from pathlib import Path
D = Path(__file__).resolve().parent / "data"
o = pd.read_parquet(D / "pred_open.parquet", filters=[("d", ">=", pd.Timestamp(2017, 1, 1))]); rng = np.random.default_rng(22)
lse = set(pd.read_parquet(D / "pairs.parquet", columns=["symbol"]).symbol); o["ls"] = o.sym.str.replace("-", ".", regex=False)
miss = ~o.ls.isin(lse); print("not listed at LSE:", round(miss.mean() * 100, 2), "% of stock-days"); 
days = np.concatenate([rng.permutation(v)[: int(np.ceil(len(v) * .45))] for _, v in pd.Series(o.d.unique()).groupby(pd.Series(o.d.unique()).dt.year)]); days = rng.permutation(days)
o = o[o.d.isin(days)]; o["aga"] = o.ga.abs(); P = []
def top(u, col, k, asc, tag): v = u.sort_values(col, ascending=asc).groupby("d").head(k)[["d", "sym", "ls"]]; v["tag"] = tag; P.append(v)
top(o[o.adv >= 1e8], "pr", 5, True, "S"); top(o[(o.adv >= 1e7) & (o.adv < 1e8)], "pr", 2, True, "H"); top(o[o.adv >= 5e7], "aga", 5, False, "P"); top(o[o.adv >= 5e7], "pr", 1, False, "L")
p = pd.concat(P).groupby(["d", "sym", "ls"]).tag.agg("".join).reset_index(); print("missing at LSE among picks", (~p.ls.isin(lse)).mean()); p = p[p.ls.isin(lse)]
p["k"] = p.d.map({d: i for i, d in enumerate(days)}); p = p.sort_values(["k", "sym"]).reset_index(drop=True); p.to_parquet(D / "picks.parquet"); print(len(days), len(p), p.tag.value_counts().head(8).to_dict(), p.groupby(p.d.dt.year).size().to_dict())
