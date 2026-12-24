"""Everything after a date replaced by other days: no fast voter weight, clocked target before it may move."""
from gap1 import *; import core
VB = np.minimum(np.load(R20 / "data/final_W.npz")["W"].astype("float64"), .10); base = None; z = dict(np.load(R20 / "data/panel.npz")); real = np.load
def tgt(F): X = np.stack([F.voter(v) for v in GRID]); return F.plus(VB, F.fin(F.weights(F.pick(X))))
a = tgt(F); c = F.at("2023-06-01"); g = np.random.default_rng(2)
for k in ("O", "H", "L", "C", "R", "val", "prev", "vw", "src", "X"): x = z[k].copy(); i = g.integers(3000, c, len(x) - c - 1); x[c + 1:] = x[i]; z[k] = x
np.load = lambda p, *q, **k: z if "panel.npz" in str(p) else real(p, *q, **k); G2 = Fast(core.load()); np.load = real; b = tgt(G2); s = F.b0; print("cut", F.days[c].date(), "moved before:", int((abs(a[s:c + 1] - b[s:c + 1]) > 1e-9).sum()), "after:", int((abs(a[c + 1:] - b[c + 1:]) > 1e-9).sum()))
