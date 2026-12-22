"""Self-check of the two rebuilt simulators on made-up prices."""
import numpy as np, lock_book as lb
from lock_book import *
import pandas as pd
p = np.r_[np.full(50, 100.), np.linspace(100, 90, 11), np.full(20, 90.)]; lo = 500; lb.U[:] = [dict(p=p, lo=lo, tk="X")]
C = pd.DataFrame([dict(n=0, b=15, i=lo + 50, e=lo + 60, mc=2e9, gain=.5, dv=np.nan, tk="X", src="F")])
r = sim(C, (15, 0, "all", 1e7), bor=0, hedge=False); got = np.prod(1 + r) - 1; assert abs(got - (.25 * .10 - .25 * .0008 * 1.9)) < 2e-4, got      # 10% fall on a quarter of the money
r2 = sim(C, (15, 0, "all", 1e7), bor=1, hedge=False); assert got - (np.prod(1 + r2) - 1) > .25 * .9 * 10 / 365 * .9      # borrow is charged by calendar day
import ins_book as ib
t = int(np.flatnonzero(ib.yr == 2014)[5]); f = pd.DataFrame([dict(path=[1.0, 1.02, 1.04, 1.05] + [1.05] * 7, ent=t, cik="a", op=1, cM=0., x3=t + 3, m3=0)]); r = ib.book(f, 3, np.array([1.]), {y: .5 for y in range(2009, 2027)}, 5); assert abs(np.prod(1 + r) - 1.01) < 1e-9      # +5% on a fifth
print("ok")
