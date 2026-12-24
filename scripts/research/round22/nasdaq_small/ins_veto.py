"""Insider Scorecard (round 19, measured spread) with purchases left out when the company's latest filing score is among the worst 10 or 20%; against random vetoes of the same size. Own process: round 19's modules."""
import sys; sys.dont_write_bytecode = True
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parents[1] / "round19/us_factory"))
import sim as S
from ridge2 import *
z = np.load(D / "Q.npz"); Q = {h: z[str(h)] for h in (3, 5, 10)}; x = np.load(HERE / "data/ins_sink.npy"); assert len(x) == len(f); S.SPREAD = True
def go(m): return book({h: np.where(m, np.nan, q) for h, q in Q.items()}).mean(axis=1)["2016":]
def out(nm, s): print(nm, stats(s), by_year(s), flush=True)
b = go(np.zeros(len(f), bool)); out("as it is", b)
for c in (.1, .2, .3): m = x < c; s = go(m); out(f"without sink rank < {c} ({int((m & (Q[5] >= .9)).sum())} of {int((Q[5] >= .9).sum())} picks)", s); d = s - b; print("   gain a year %.2f, t %.1f" % (252 * 100 * d.mean(), d.mean() / d.std() * len(d) ** .5), flush=True)
r = np.random.default_rng(1); g = []; m0 = x < .1; share = (m0 & (Q[5] >= .9)).sum() / (Q[5] >= .9).sum()
for _ in range(12): g.append(stats(go(r.random(len(f)) < share))["cagr"])
print("12 random vetoes of the same size: mean %.1f best %.1f" % (np.mean(g), max(g)))
