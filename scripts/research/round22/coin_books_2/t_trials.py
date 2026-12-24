"""trials.csv: every version this lab ran, from the saved daily returns; searches whose versions were only averaged get one row with their count."""
from sim import *
rows = []; D = ME / "data"
for p in sorted([*D.glob("a1_*.parquet"), D / "a2.parquet", D / "a3.parquet", D / "a4.parquet", *D.glob("a5_*.parquet"), D / "c1.parquet", D / "c3.parquet", D / "c4.parquet", D / "c5.parquet", D / "e1.parquet", D / "j1.parquet", *D.glob("v1_*.parquet")]):
    X = pd.read_parquet(p)
    for c in X:
        x = X[c].dropna()
        if len(x) > 60: s = st(x); rows.append(dict(test=p.stem, version=str(c), versions=1, **{k: round(v, 3) for k, v in s.items()}, years=yr(x)))
for t, v, n in (("c2_sets", "243 lean versions on each of 14 exchange sets, averaged, none chosen", 14 * 243), ("c5_fresh", "243 lean versions on Binance alone, Dec 2022 to Oct 2023, averaged", 243), ("r3_parts", "parts of the lean, one simple book each", 17), ("f2_interval", "funding clock switches and notices: groups, sides, holds, stops", 30), ("b2_band", "random skips and January choices", 6), ("z1_final", "bands and half-year choices of three mixes, Miner All", 40), ("z2_crowd", "Crowd Fade account, checks, steady swing", 14), ("a6_flowcrowd", "Flow Book v2 with the crowd read on more exchanges", 4), ("o1_trap", "OKX value trap checks", 6)): rows.append(dict(test=t, version=v, versions=n))
T = pd.DataFrame(rows); T.to_csv(ME / "trials.csv", index=False); print("versions", int(T.versions.sum()), "rows", len(T))
