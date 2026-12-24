"""Step 2: which new books help round 21's six? Changes first (old and new form of one book from one simulator), then every other book on top. `later` books are measured and kept apart."""
from mix22 import *
R, R2, T, D = data(); rows = []; t0 = lambda n, *a: [x for x in B6 if x not in a] + n; cols = ["name", "fc", "yr", "sr", "dd", "wm", "x2", "plan", "bad", "half", "h_yr", "added", "gain", "glo", "ghi", "t"]
base = {f: row(R, R2, D, T, "round 21's six, measured again", B6, fc=f) for f in (1., 2.)}
def go(name, menu, f, b): r = row(R, R2, D, T, name, menu, fc=f); r |= dict(added=added(r, b), **gain(r["x"], b["x"])); rows.append(r); return r
for f in (1., 2.):
    rows.append(base[f] | dict(added=0.))
    r21 = row(R, R2, D, T, "round 21's six, as round 21 measured them", S6, fc=f); rows.append(r21 | dict(added=added(r21, base[f])))
    for n, m in (("Lean All Exchanges for Lean", t0(["lean_all"], "lean_old")), ("Both leans in one for Lean", t0(["lean_two"], "lean_old")), ("Lean on OKX coins alone for Lean", t0(["leanokx2"], "lean_old")), ("(later) Crowd Fade for Lean", t0(["crowdf"], "lean_old")), ("Vote sooner, chosen band", t0(["vote_new"], "vote_old")), ("Vote sooner, 1% band", t0(["vote_new1"], "vote_old")),
                 ("Neural Three on five weekdays", t0(["three_new"], "three_old")), ("Filing Drift, fresh news only", t0([FN], FO))): go(n, m, f, base[f])
q = table(rows, "changes.csv"); print(q[cols].to_string(index=False), flush=True)
