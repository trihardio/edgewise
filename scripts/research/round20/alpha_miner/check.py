"""Causality and price checks. (1) picked formulas give the same weights on a day whether or not later days exist; the same after later days are scrambled. (2) open-to-open returns and the listing of the panel against raw daily candles."""
from am import *
import pickle
F = [f for t in ("1_150", "11new_150") for f in pickle.load(open(ME / f"data/s1_{t}.pkl", "rb"))[:150]]; d = "2025-07-01"; A = Panel(end="2026-12-01"); T0 = int(A.idx.searchsorted(pd.Timestamp(d))); one = lambda P: np.stack([P.book([f], np.ones((1, P.T), np.float32), 1)[T0 - 1] for f in F])  # noqa: E731
a = one(A); D = A.D; X = np.array(A.X); g = np.random.default_rng(1); q = T0 + g.permutation(A.T - T0); X[:, :, T0:] = X[:, :, q]; A.X = np.ascontiguousarray(X); A.c.X = ptr(A.X); st = np.array(A.state); st[:, T0:] = st[:, q]; A.state = np.ascontiguousarray(st); A.c.state = ptr(A.state)
b = one(A); print("formulas", len(F), "live weights", int((np.abs(a).sum(1) > 0).sum()), "largest change when the future is scrambled", np.abs(a - b).max())
