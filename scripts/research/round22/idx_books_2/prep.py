"""Cache the round 20 reviewer's arrays as .npy so every test maps them instead of loading 1 GB. prep.py old|new (new = repaired table of lab idx_dead)."""
import sys, pathlib, numpy as np
ME = pathlib.Path(__file__).resolve().parent; RR = ME.parents[1]; which = sys.argv[1]
root = RR if which == "old" else ME.parent / "idx_dead/data/mirror/new/scripts/research"
sys.path.insert(0, str(root / "round20/review_idx_improve")); import core
out = ME / "data" / which; out.mkdir(parents=True, exist_ok=True); D = core.load()
def put(k, v): v = np.asarray(v); np.save(out / f"{k}.npy", np.ascontiguousarray(v, "float32" if v.dtype.kind == "f" and v.ndim == 2 else None))      # C order: the engine reads raw memory
for k, v in D.items(): put(k, v.values if k == "days" else [str(x) for x in v] if k == "names" else v)
put("F", core.pd.DataFrame(D["C"]).ffill().to_numpy())
yr = D["days"].year; ok = D["pool"]; print(which, D["C"].shape, D["days"][0].date(), D["days"][-1].date(), "pool a day by year", {y: int(ok[yr == y].sum(1).mean()) for y in range(2008, 2027, 3)})
