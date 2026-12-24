"""The director sales only I flag: is the text a sale, a repo, a pay plan? Then the pool without Leaders five."""
import pandas as pd, numpy as np
from pathlib import Path
H = Path(__file__).resolve().parent; R20 = H.parents[1] / "round20"; x = pd.read_parquet(R20 / "idx_ownership/data/lk/parsed.parquet"); A = pd.read_parquet(H / "data/my_idx_flags.parquet"); G = pd.read_parquet(H.parent / "vetoes/data/idx_flags.parquet")
k = lambda f: set(zip(f[f.kind == "dirsell"].code, f[f.kind == "dirsell"].d0)); d = k(A) - k(G); x["d0"] = x.t.dt.normalize() + pd.to_timedelta((x.t.dt.hour >= 16).astype(int), "D")
for c in ("IMPC", "CYBR", "BFIN", "MMIX", "TAPG", "HILL", "NSSS"):
    z = x[(x.code == c) & x.d0.isin([b for a, b in d if a == c]) & (x.insider == "Ya") & (x.n1 < x.n0)].head(1)
    for q in z.itertuples(): b = " ".join(str(q.body).split()); i = b.find("Tujuan Transaksi"); print(c, q.d0.date(), q.who[:30], f"{q.n0:.4g}->{q.n1:.4g}", q.types, "|", b[max(i, 0):max(i, 0) + 260])
R = {p.stem[3:]: pd.read_parquet(p, columns=["base", "full"])["2022":] for p in sorted((H / "data").glob("i6_*.parquet"))}; S = lambda x: (round(100 * ((1 + x).prod() ** (242 / len(x)) - 1), 1), round(x.mean() / x.std() * 242 ** .5, 2), round(100 * ((1 + x["2026"]).prod() - 1), 1))
for o in R: P = (sum(z for b, z in R.items() if b != o) / 8).dropna(); q = P.full - P.base; print("without", o, S(P.base), S(P.full), "t", round(q.mean() / q.std() * len(q) ** .5, 2))
M = pd.concat({b: z.full - z.base for b, z in R.items()}, axis=1)["2026"]; print("best 2026 days of the gain, Leaders five", (100 * M["leaders5"]).nlargest(5).round(1).to_dict())
