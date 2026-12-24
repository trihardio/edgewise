import numpy as np, pandas as pd
from pathlib import Path
H = Path(__file__).parent; R = H.parents[1]
z = np.load(H.parent / "ndx_rotation/data/ndx.npz", allow_pickle=True)
for k in z.files: a = z[k]; print(k, a.shape, a.dtype, str(a.ravel()[:3])[:80])
w = pd.read_parquet(R.parents[1] / "data/cache/watched_winners/us_bars.parquet", columns=["day", "sym"]); g = w.groupby("sym").day.agg(["min", "max"]); print("us_bars", len(g))
print(g.reindex(["ANT", "MDLN", "GM", "HLT", "KMB", "ALNY", "CRWV", "DXCM", "MCHP", "ODFL", "QQQ", "SPCX", "MRNA", "WBD", "SPY", "ALAB", "NBIS", "RKLB", "TER", "HONA", "KHC"]).to_string())
print(open(R / "round22/ndx_rotation/data/map.txt").read()[:200] if (R / "round22/ndx_rotation/data/map.txt").exists() else "")
print(pd.read_parquet(R / "round22/ndx_rotation/data/map.parquet").head(3).to_string())
