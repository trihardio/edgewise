"""The extended panel against the lab's own December panel (dec.PX): same facts, same rows."""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parent))
from panel_ext import *
E0 = Ext(pd.Timestamp("2026-12-22", tz="UTC"))
from build_wide import build
A = build(E0); A.to_parquet(DATA / "wide_ext.parquet"); print(A.shape)
import dec
B = build(dec.PX()); print(B.shape, list(A) == list(B), (A.d == B.d).all() and (A.s == B.s).all())
g = pd.Series({c: float(np.nanmax(np.abs(A[c].to_numpy(float) - B[c].to_numpy(float)))) for c in A}); m = pd.Series({c: int((A[c].isna() != B[c].isna()).sum()) for c in A})
print("largest gaps", g.nlargest(8).to_dict(), "missing in one only", m[m > 0].to_dict())
