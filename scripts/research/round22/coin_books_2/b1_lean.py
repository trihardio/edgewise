"""Big Money Lean's daily targets and prices: rolling chain (as traded) and the average of all 243 versions."""
from sim import *
import os
L = RR / "round20/review_insider_crypto"; sys.path.insert(0, str(L)); import r2_lean as r2
r, f, can = r2.returns(); W = np.load(L / "data/my_weights.npz"); print({k: W[k].shape for k in W.files})
P = pd.DataFrame(r2.O).ffill().to_numpy(); i = pd.Series(range(len(r2.grid)), r2.grid).reindex(r2.days + pd.Timedelta(days=1, hours=4)).to_numpy()
w = W["W"].astype(float); x = pd.Series(r2.pnl(w, r, f, .0015)[0], r2.days); line("round 20's sum, resizing not charged", x["2023-11":"2026-12-21"])
np.savez(ME / "data/lean.npz", W=w.astype(np.float32), ret=r.astype(np.float32), net=(r - f).astype(np.float32), alive=can, days=r2.days.to_numpy(), cols=np.array(r2.C), side=sides(r2.C), side0=sides(r2.C, 0), M=r2.M)
