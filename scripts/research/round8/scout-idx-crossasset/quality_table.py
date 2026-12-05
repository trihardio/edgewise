"""Per-series data quality from the cached Yahoo downloads: bars, first/last, years (>=2009) with >5% flat bars (O=H=L=C) and >5% zero-volume bars."""
import sys, pandas as pd
from pathlib import Path
CACHE = Path(__file__).resolve().parents[4] / "data/results/research/round8/scout-idx-crossasset/cache"
for t in sys.argv[1:]:
    d = pd.read_csv(CACHE/(t.replace("^","_").replace("=","_")+".csv"), index_col=0, parse_dates=True).dropna(subset=["Close"])
    flat = ((d.Open == d.High) & (d.High == d.Low) & (d.Low == d.Close)).groupby(d.index.year).mean()
    z = (d.Volume == 0).groupby(d.index.year).mean()
    f = {int(k): round(v, 2) for k, v in flat.items() if v > .05 and k >= 2009}; zz = {int(k): round(v, 2) for k, v in z.items() if v > .05 and k >= 2009}
    print(f"{t:8} n={len(d)} {d.index.min().date()}..{d.index.max().date()} flat>5%: {f or '-'} zeroVol>5%: {zz or '-'}"[:300])
