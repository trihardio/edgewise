"""New quarterly rule (May 2026 on): members ranked outside the first 125 at the reference day, and the first outsiders"""
from wts import *
from wl import cand
from picks import OUTX
for d in ("2026-05-29", "2026-08-31", "2026-11-30"):
    s = ix(d, "right") - 1; v = mval(s) / 1e9; c = [x for x in cand(s, 60) if x[0] not in OUTX]; o = np.array([x[1] for x in c]); rows = []
    for n in np.flatnonzero(M[s] & np.isfinite(v)): rows.append((1 + int((v[M[s] & np.isfinite(v)] > v[n]).sum()) + int((o > v[n]).sum()), nm[n], round(v[n], 1)))
    rows.sort(reverse=True); print(days[s], "lowest members (rank, value):", " ".join(f"{t}#{r}({x})" for r, t, x in rows[:14]), "| first in line", " ".join(f"{t}{x:.0f}" for t, x, _ in c[:9]))
