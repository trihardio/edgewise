"""The lab's own engine: as it ran, then with the true quoted price for lots (and no peek at a flat close)."""
from simple import *
C10 = dict(smax=.1); A, B = votesS("L", 40), vN(20)[0]; W = joined(A, B); t = os.environ.get("FIX", "") + os.environ.get("GT", "g"); np.save(ME / f"data/W_{t}.npy", W); r = q(W, **C10); r.to_csv(ME / f"data/ret_{t}.csv")
full("claimed book", r); show("  leaders voters only", q(joined(A, A), **C10)); show("  neural voters only", q(joined(B, B), **C10)); show("  no 10% cap", q(W)); show("  no interest", q(W, **{**C10, "rate": 0.})); show("  one session late", q(W, lag=1, **C10)); show("  2x costs", q(W, k=2., **C10)); show("  Rp 1 bn", q(W, cap=1e9, **C10))
