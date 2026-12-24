"""new 1 check: build the intended targets on the repaired table with refitted nets, other clocks, look-ahead check, then the comparison. Any other table: the comparison only (targets come from intent.py)."""
from voters import *
import sooner2, time
A = " ".join(sys.argv[1:]).split(); w = A[0]
if len(A) > 2:
    s = D(w); L, PL = leaders_leg(s); N5 = neural_leg(s); W = target(L, N5); np.save(s.path / "W5i.npy", W.astype("float32")); np.save(s.path / "IL.npy", L); np.save(s.path / "IN5.npy", N5)
    z, c = scrambled(w, "2024-07-01"); W2 = target(leaders_leg(z)[0], neural_leg(z)); d_ = np.abs(W2 - W).max(1); print("days in the table", s.T, "cut at", s.days[c].date(), "row", c, "| largest gap in the targets before the cut", float(d_[s.at("2010-01-01"):c].max()), "| mean gap after it", float(d_[c:].mean().round(3)), flush=True); del z, W2
    sooner2.ev(w)
elif w == "new": import extras; extras.go("new") if (D("new").path / "W5i.npy").exists() else print("no targets yet")
else: sooner2.ev(w)
