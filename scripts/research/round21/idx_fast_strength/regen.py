"""c4.py once imported round 20's c2.py by mistake (same file name), which rewrote five arrays in round20/idx_improve/data with the repaired price in memory. This rebuilds them as round 20's own code does,
into data/r20_regen/ here, and compares. It writes nothing in round 20's folder."""
import sys, pathlib; sys.dont_write_bytecode = True
import numpy as np
ME = pathlib.Path(__file__).resolve().parent; OUT = ME / "data/r20_regen"; I20 = ME.parents[1] / "round20/idx_improve"; real = np.save
np.save = lambda f, a, **k: real(OUT / pathlib.Path(f).name, a, **k)
sys.path = [str(I20)] + [p for p in sys.path if p != str(ME)]
import c2
for f in sorted(OUT.glob("*.npy")):
    a, b = np.load(f, mmap_mode="r"), np.load(I20 / "data" / f.name, mmap_mode="r"); print("REGEN", f.name, "same" if np.array_equal(a, b) else f"differs: {np.mean(a != b):.4%} of cells, largest {np.abs(a - b).max():.4f}")
