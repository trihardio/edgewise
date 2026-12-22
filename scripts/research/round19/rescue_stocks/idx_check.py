"""No-lookahead check: rebuild the Trend State candidates and rankings from data cut at three dates; the last 60 sessions must equal the full build."""
import os, subprocess, sys, numpy as np
from pathlib import Path
D = Path(__file__).parent / "data"
if __name__ == "__main__":
    full, tr, ref = np.load(D / "idx.npz"), np.load(D / "idx_tr.npz"), np.load(D / "state.npz")
    for cut in (2000, 3800, 5900):
        np.savez(D / "idx_cut.npz", **{k: full[k][:, :cut] if k == "S" else full[k] if k in ("sym", "rules") else full[k][:cut] for k in full.files}); m = tr["ev"][:, 0] < cut - 60
        np.savez(D / "idx_tr_cut.npz", **{k: tr[k] if k == "fam" else tr[k][:, m] if k == "F" else tr[k][m] for k in tr.files}); (D / "state_cut.npz").unlink(missing_ok=True)
        subprocess.run([sys.executable, "-c", "import idx_state"], cwd=D.parent, env={**os.environ, "IDX_SRC": "_cut"}, check=True); c = np.load(D / "state_cut.npz")
        a, b = (z["ev"][:, 0] >= cut - 60 for z in (ref, c)); a &= ref["ev"][:, 0] < cut
        assert (ref["ev"][a] == c["ev"][b]).all() and np.allclose(ref["R_resmom"][a], c["R_resmom"][b], rtol=1e-3, atol=1e-3, equal_nan=True) and np.allclose(ref["R_lowvol"][a], c["R_lowvol"][b], rtol=1e-4, equal_nan=True); print("cut", cut, "same", int(a.sum()), "candidates")
    for f in ("idx_cut", "idx_tr_cut", "state_cut"): (D / f"{f}.npz").unlink()
