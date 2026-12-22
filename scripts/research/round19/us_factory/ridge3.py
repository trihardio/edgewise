"""One attempt to dodge the spread: learn on returns net of the measured spread and skip stocks whose measured half-spread is over a limit."""
import sim as S
from ridge2 import *
S.SPREAD = True; cm = 2 * cost_side(f); Q = {h: score(h, np.asarray(f[f"a{h}"].clip(-.3, .5) - cm))[0] for h in H}
for lim in (9, .010, .006, .004):
    q = {h: np.where(np.asarray(f.hs > lim), -1, Q[h]) for h in H}; S.SPREAD = True; s = book(q).mean(axis=1); x2 = stats(book(q, mult=2).mean(axis=1)); S.SPREAD = False; print("limit", lim, "measured cost", stats(s), "2x", x2["cagr"], "assumed cost", stats(book(q).mean(axis=1)), by_year(s) if lim == .006 else "", flush=True)
