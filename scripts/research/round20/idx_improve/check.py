from simple import *
A, B = votesS("L", 40), votesS("N", 30); W = joined(A, B)
print("== cap on one stock (gap and suspension risk)")
for c in (.08, .1, .12, .15, .2, 1.): show(f"stock at most {c:.0%}", q(W, smax=c), False); show("    Rp 1 bn", q(W, smax=c, cap=1e9), False)
print("== all 864 + 60 versions vote, no yearly choice"); W9 = joined(votesS("L", 864), votesS("N", 60)); np.save(ME / "data/W_all.npy", W9)
for c in (.1, .15, 1.): full(f"everybody votes, stock at most {c:.0%}", q(W9, smax=c), c == .15)
