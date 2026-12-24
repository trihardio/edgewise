"""Table "lab": my old table with the lab's own training labels (for the luck of a refit). -> data/E_lab.parquet, X_lab.npy, Rs_lab.npy (links)"""
import os, numpy as np, pandas as pd; from pathlib import Path
W = Path(__file__).resolve().parent / "data"; w = np.load(W.parents[2] / "round21/filing_drift_2/data/ev_qo.npz"); e = pd.read_parquet(W / "E_old.parquet"); assert (e.j.values == w["j"]).all() and (e.a0.values == w["a0"]).all()
for h in (10, 21, 42): e[f"y{h}"] = w[f"y{h}"].astype("f8")
e["a"] = w["a"]; e.to_parquet(W / "E_lab.parquet")
for a, b in (("X_old.npy", "X_lab.npy"), ("Rs_old.npy", "Rs_lab.npy")):
    if not (W / b).exists(): os.link(W / a, W / b)
print("ok")
