"""The six nets of 'netm' two more ways: other seeds and other training days (s2_), and without the dividend and sector facts (nd_)."""
import nn, model as M
from nn import *
p = px(); L = pd.read_parquet(D / "long.parquet"); base = [c for c in L if c not in "ij"]; rk = [c for c in base if not c.startswith("m_") and L[c].max() <= 1.0001]; mk = [c for c in base if c.startswith("m_")]; y60 = labels(p, L, "r60")[0]; i = L.i.to_numpy()
def go(tag, drop, phase, cls):
    nn.MLPRegressor = cls; M.fit = nets("32x16", 8, 4)
    for n, sp, m in (("x20", "x20", 0), ("x60", "x60", 0), ("x120", "x120", 0), ("tr", "tr", 0), ("trm", "tr", 1), ("x60m", "x60", 1)):
        t0 = time.time(); c = [k for k in rk if k not in drop] + (mk if m else []); s, y, _ = roll(p, L, c, sp, "nn", step=1 if phase else 5, rows=i % 5 == phase if phase else None); np.save(D / f"pred_{tag}_{n}.npy", s); j = judge(p, L, s, y60); print(tag, n, "top", float(j["top"]), " ".join(f"{v:g}" for v in j["yr_top"].values()), f"{time.time() - t0:.0f}s", flush=True)
go("s2", [], 2, lambda **k: MLPRegressor(**(k | {"random_state": k["random_state"] + 100}))); go("nd", ["dy", "sec63", "sec252", "secbr", "rel63", "rel252"], 0, MLPRegressor)
