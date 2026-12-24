"""What the shared price tables hold (shapes, dates, exchange field)."""
import numpy as np, duckdb
from pathlib import Path
R = Path(__file__).resolve().parents[2]; U = R / "round19/us_factory/data"
z = np.load(U / "meta.npz", allow_pickle=True)
for k in z.files: a = z[k]; print("meta", k, a.shape, a.dtype, str(a[:2])[:80], str(a[-2:])[:80])
for k in ("R", "P", "Pf", "O", "DV", "MC"): a = np.load(U / f"{k}.npy", mmap_mode="r"); print(k, a.shape, a.dtype)
c = duckdb.connect()
for f in ("yh", "ipo", "forms", "tk", "idx", "cat", "short", "ftd"):
    p = U / f"{f}.parquet"
    if p.exists(): print(f, c.execute(f"select count(*) from '{p}'").fetchone()[0], c.execute(f"select * from '{p}' limit 1").df().to_dict("records")[0].__str__()[:300])
u = np.load(R / "round19/rescue_stocks/data/us.npz", allow_pickle=True)
for k in u.files:
    try: a = u[k]; print("us", k, a.shape, a.dtype, str(a.ravel()[:2])[:60], str(a.ravel()[-2:])[:60])
    except Exception as e: print("us", k, e)
