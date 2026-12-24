"""Filing Drift's rows, repaired fills, scores and forward returns -> data/fd.npz (own process: its `lib` clashes with ours)"""
import sys; sys.dont_write_bytecode = True
from pathlib import Path
import numpy as np
R = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(R / "round20/us_fundamentals")); sys.path.insert(0, str(R / "round21/filing_drift_2"))
from prints import repair, load, DD
e, g = load("qo", "full3"); e, g = repair(e, g); z = np.load(DD / "ev_qo.npz"); print(z["y21"].shape, z["y21"].dtype, len(g), z["names"][:8])
np.savez(Path(__file__).parent / "data/fd.npz", g=g, **{k: e[k] for k in ("mc", "px", "hs", "a", "a0", "j", "opn", "g0")}, y21=z["y21"], y42=z["y42"], y63=z["y63"], y10=z["y10"], gain=z["gain"])
