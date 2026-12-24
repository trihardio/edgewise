"""Third list, fixed 2026-12-24 16:20: same random days and order. The gain of both sides falls in the first half hour, so U and V need 09:20-10:31 only (the close is in the daily bars).
U / V = lowest / highest of model2 at $100m+ (no uptick-rule names on the short side): 7 each a day, 20 each on every fifth day (to re-rank on pre-market prices). P = 5 in-play names, full day, first 300 remaining days."""
import numpy as np, pandas as pd
from pathlib import Path
D = Path(__file__).resolve().parent / "data"; p = pd.read_parquet(D / "picks_all.parquet"); kd = p.drop_duplicates("d").set_index("d").k; k0 = int((D / "k0.txt").read_text())
o = pd.read_parquet(D / "pred2.parquet", columns=["sym", "d", "pu", "adv", "plow"], filters=[("d", ">=", pd.Timestamp(2017, 1, 1))]); o = o[o.d.isin(kd.index) & (o.adv >= 1e8)]; o["k"] = o.d.map(kd); o["ls"] = o.sym.str.replace("-", ".", regex=False)
o["n"] = np.where((o.k - k0) % 5 == 0, 20, 7); s = o[~(o.plow <= -.10)]; u = s[s.groupby("d").pu.rank(method="first") <= s.n].assign(tag="U"); v = o[o.groupby("d").pu.rank(method="first", ascending=False) <= o.n].assign(tag="V")
q = pd.concat([p[["d", "sym", "ls", "k", "tag"]].assign(tag=lambda x: x.tag.str.replace("U", "")), u[["d", "sym", "ls", "k", "tag"]], v[["d", "sym", "ls", "k", "tag"]]]).groupby(["d", "sym", "ls", "k"]).tag.agg("".join).reset_index()
lse = set(pd.read_parquet(D / "pairs.parquet", columns=["symbol"]).symbol); print("missing", {t: round((~q[q.tag.str.contains(t)].ls.isin(lse)).mean(), 3) for t in "UVP"}); q = q[q.ls.isin(lse)]; q.to_parquet(D / "picks_all.parquet")
q["full"] = q.tag.str.contains("P") & (q.k < k0 + 300); w = q[q.full | q.tag.str.contains("U|V")].sort_values(["k", "sym"]); w.to_parquet(D / "picks3.parquet"); print(len(w), w.full.sum())
