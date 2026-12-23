"""Yearly walk-forward rank models with and without link facts, same rows, seeds and settings (round 19's own trainer). args: set:kind:spec ..."""
import sys, pathlib, time
sys.dont_write_bytecode = True; ME = pathlib.Path(__file__).resolve().parent; D = ME / "data"; M = ME.parents[1] / "round19/ml_idx"; sys.path.insert(0, str(M))
import numpy as np, pandas as pd, model as m
import pyarrow.parquet as pq
p = m.px(); names = pq.read_schema(M / "data/long.parquet").names; base = [c for c in names if c not in "ij" and not c.startswith("m_")]; off = int(np.searchsorted(p["idx"], pd.Timestamp("2006-02-01"))); mom = ["smooth", "hi250", "ma100", "vol60", "val20"]
for a in sys.argv[1:]:
    st, kind, spec, *sd = a.split(":"); t0 = time.time(); L = pd.read_parquet(M / "data/long.parquet", columns=["i", "j"] + (base if st in ("base", "both") else mom if st == "mix" else []))
    if kind == "ridge" and st in ("base", "both"): L = L.drop(columns=[c for c in base if L[c].max() > 1.0001])
    if st != "base": X = pd.read_parquet(D / "links_long.parquet"); L = pd.concat([L, X], axis=1); del X
    cols = [c for c in L if c not in "ij"]; S = int(sd[0]) if sd else 0
    if S: f0 = m.fit; m.fit = lambda k, X, y, w, seed=0: f0(k, X, y, w, seed=100 * S)
    s, y, imp = m.roll(p, L, cols, spec, kind, rows=(L.i >= off).to_numpy()); np.save(D / f"pr_{st}_{kind}_{spec}_{S}.npy", s); print(a, len(cols), m.judge(p, L, s, y), f"{time.time() - t0:.0f}s", flush=True)
    if imp is not None: print("   gain:", " ".join(np.array(cols)[np.argsort(-imp)[:16]]), flush=True)
    if S: m.fit = f0
