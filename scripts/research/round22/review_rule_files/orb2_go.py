"""Shared by orb2.py and orb4.py: one line of results over both periods."""
import numpy as np, pandas as pd
from orb import *
ST = dict(old="2020-05-29", new="2025-04-24"); A = {n: load(n) for n in ST}; S = {n: signals(A[n]) for n in ST}; L = pd.read_csv(H.parent / "rule_files/returns_opening_range_v4.csv", index_col=0, parse_dates=True).ret
def go(name, sg=None, ns=5, **k):
    out = []; P = []
    for n in ST:
        z = (sg or S)[n]; z = z if isinstance(z, list) else [z] * ns; log = []; M = pd.concat([run(A[n], z[i], seed=i, start=ST[n], log=log, **k) for i in range(ns)], axis=1); P.append(M)
        c = sorted(float(stats(M[x])["cagr"]) for x in M); R = np.array([q[5] for q in log]); out.append(f"{n} {np.median(c):5.1f} ({c[0]}..{c[-1]}) fall {np.median([stats(M[x])['dd'] for x in M]):.1f} R {R.mean():+.2f} n {len(R) // ns}")
    J = pd.concat(P); y = len(J) / 242; e = [100 * ((1 + J[x]).prod() ** (1 / y) - 1) for x in J]; a = J.mean(axis=1); print(f"{name:36s}", " | ".join(out), f"| joined median {np.median(e):.1f} sharpe {np.median([J[x].mean() / J[x].std() * 242 ** .5 for x in J]):.2f}", flush=True); return J
