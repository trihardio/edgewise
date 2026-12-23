"""Slow versions of peer momentum: daily decisions, smoothed weights, so that costs are paid on fewer trades."""
import os; os.environ["S"] = "24"
from scan1 import *
def tab(fam, ver, W):
    d = show(G, fam, ver, W, pr=False); f = np.flatnonzero(np.abs(W).sum(0) > 0)[0]; return d
rows = []
U50 = G.U & np.repeat(uni(50), 24//G.S, 1)
for k in (24, 72, 168, 336, 672):
    x = G.at(rsum(e, k)); q = G.sig*np.sqrt(k); p = peer(x)/q; ow = x/q
    for nm, s in (("own", ow), ("peer", p), ("own+peer", np.nan_to_num(ow)*.15+p)):
        for un, UU in (("100", None), ("50", U50)):
            for hl in (0, 3, 7): show(G, "scan2nomeme", f"{nm} {k//24}d U{un} hl{hl}", G.ls(s, 15 if un == "100" else 10, U=UU, hl=hl), pr=False)
