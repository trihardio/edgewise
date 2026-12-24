"""Large companies that told the SEC of a listing change (8-K item 3.01), 2018 on: the only free dated trace of a move to Nasdaq"""
from panel import *
import duckdb
c = duckdb.connect(); c.execute("set memory_limit='500MB'; set threads=2"); f = c.execute(f"select cik, fd::date d, items from '{U}/idx.parquet' where form='8-K' and items like '%3.01%' and fd>='2011-01-01'").df(); f["j"] = f.cik.map(CK); f = f.dropna(); f["i"] = [ix(d) for d in f.d]; m2 = np.load(D / "mc2.npz"); J = {int(j): k for k, j in enumerate(m2["J"])}; B = m2["B"]
def mc(i, j): i = min(i, T - 1); a = float(MC[i, j]); return a if np.isfinite(a) else float(B[i, J[j]]) if j in J else np.nan
f["mc"] = [mc(i, int(j)) / 1e9 for i, j in zip(f.i, f.j)]; YS = z["YS"].astype(str); now = set(x.split("|")[0] for x in open(D / "nasdaqlisted.txt", encoding="utf-8")); f["t"] = YS[f.j.astype(int)]; f["alive"] = LAST[f.j.astype(int)] - f.i
g = f[(f.mc > 6) & (f.alive > 60)].sort_values("d"); print(" ".join(f"{str(r.d)[:10]}:{r.t}{'N' if r.t in now else ''}({r.mc:.0f})" for r in g.itertuples()))
