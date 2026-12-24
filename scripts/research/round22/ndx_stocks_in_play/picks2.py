"""Second list, fixed 2026-12-24 15:55 after the first 124 days showed that the Yahoo open is a real price: same random days, same order.
U = the 7 lowest of model2 (`pu`) at $100m+ (uptick-rule names out) on every day; P = the 5 in-play names as before, every day until the rows run out. S, H, L of the first list are not continued."""
import numpy as np, pandas as pd
from pathlib import Path
D = Path(__file__).resolve().parent / "data"; p = pd.read_parquet(D / "picks.parquet"); kd = p.drop_duplicates("d").set_index("d").k
o = pd.read_parquet(D / "pred2.parquet", columns=["sym", "d", "pu", "adv", "plow"], filters=[("d", ">=", pd.Timestamp(2017, 1, 1))]); o = o[o.d.isin(kd.index) & (o.adv >= 1e8) & ~(o.plow <= -.10)]
u = o.sort_values("pu").groupby("d").head(7)[["d", "sym"]]; u["ls"] = u.sym.str.replace("-", ".", regex=False); u["tag"] = "U"; u["k"] = u.d.map(kd)
lse = set(pd.read_parquet(D / "pairs.parquet", columns=["symbol"]).symbol); print("U missing at LSE", (~u.ls.isin(lse)).mean()); u = u[u.ls.isin(lse)]
q = pd.concat([p, u]).groupby(["d", "sym", "ls", "k"]).tag.agg("".join).reset_index(); q["want"] = q.tag.str.contains("U") | (q.tag.str.contains("P")); q.to_parquet(D / "picks_all.parquet")
w = q[q.want].sort_values(["k", "sym"]); w.to_parquet(D / "picks2.parquet"); print(len(w), w.tag.value_counts().head(8).to_dict(), "U also S:", (u.merge(p[p.tag.str.contains("S")], on=["d", "sym"]).shape[0] / len(u)))
