"""One fake loss found by audit.py: School Specialty split 7 for 1 in August 2017 while priced from SEC prints. Takes the jump out of the simulator's path (data/Rs_new.npy). Safe to run twice."""
import numpy as np, pandas as pd; from pathlib import Path
W = Path(__file__).resolve().parent / "data"; F = W.parents[2] / "round19/us_factory/data"; z = np.load(F / "meta.npz"); d = z["days"]; e = pd.read_parquet(W / "E_new.parquet", columns=["j", "e0", "y21"]); a = np.searchsorted(d, np.datetime64("2017-08-10")); j = int(e[(e.e0 == a) & (e.y21 < -.85)].j.iloc[0]); R = np.load(W / "Rs_new.npy", mmap_mode="r+"); w = np.flatnonzero(R[a:a + 40, j] < -.8) + a; P = np.load(W / "p2_P.npy", mmap_mode="r"); ps = int(np.flatnonzero(np.load(W / "p2.npz")["js"] == j)[0]); p = P[a - 5:a + 60, ps]
print(z["ciks"][j], "prints", p[np.isfinite(p)][:12], "jump days", d[w], R[w, j])
for t in w: R[t, j] = (1 + R[t, j]) * 7 - 1
R.flush(); print("now", R[w, j])
