"""Check: my reruns against the return files the portfolio used."""
from sims import *; import time
Wf, Wl = (np.load(D / f"W_{k}.npy") for k in ("flow", "lean")); R = pd.read_parquet(RS / "round22/portfolio/data/R.parquet", columns=["flowc", "lean_two"])
t = time.time(); f = flow_ret(Wf)["2022":]; print("flow", st(f), "file", st(R.flowc.dropna()["2022":"2026-11-30"]), "corr", round(f.corr(R.flowc), 3), round(time.time() - t)); t = time.time()
for b in (0., .001, .002): l = lean_ret(Wl, band=b)["2024-07":]; print("lean band", b, st(l), "file", st(R.lean_two.dropna()["2024-07":"2026-11-30"]), "corr", round(l.corr(R.lean_two), 3), round(time.time() - t))
