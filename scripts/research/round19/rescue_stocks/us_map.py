import sys, numpy as np, pandas as pd
from pathlib import Path
d = pd.read_parquet(Path(__file__).parent / "data/us_ev.parquet"); d = d[d.day >= "2008"]; d["era"] = pd.cut(d.day.dt.year, [2007, 2011, 2015, 2019, 2022, 2024, 2026], labels=False); rv = np.exp(d.rvol)
def line(n, m):
    x = d[m]; w = lambda h: " ".join(f"{100 * v:5.2f}" for v in x.groupby("era")[f"a{h}"].mean().reindex(range(6))); by = x.groupby("day").a5.mean(); print(f"{n:34s} n{len(x):6d} t5 {by.mean() / by.std() * len(by) ** .5:5.1f} | {w(1)} | {w(5)} | {w(20)}")
print("hedged % by era 08-11 12-15 16-19 20-22 23-24 25-26, 1d | 5d | 20d")
for nm, u in (("BIG", d.big), ("MID/SMALL", ~d.big)):
    print(nm)
    for a, b in ((.04, .08), (.08, .15), (.15, 9)):
        for q, z in (("rv<1.5", rv < 1.5), ("rv1.5-3", (rv >= 1.5) & (rv < 3)), ("rv>3", rv >= 3)):
            line(f"up {a}-{b} {q}", u & (d.r > a) & (d.r <= b) & z); line(f"down {a}-{b} {q}", u & (d.r < -a) & (d.r >= -b) & z)
