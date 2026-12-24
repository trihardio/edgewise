"""Nine IDX Books from 2021 on one table, with and without the do-not-hold list, through round 21's code (copies). nine.py old|new <book> -> data/out/9_<v>_<book>.parquet, columns none|base ... 1.0|list."""
import sys, pathlib, json; v, b = sys.argv[1:3]; D0 = pathlib.Path("scripts/research/round22/idx_dead/data").resolve(); sys.dont_write_bytecode = True; O = D0 / "out"; V = D0 / f"mirror/{v}/scripts/research/round21/vetoes"; sys.path.insert(0, str(V))
import ctypes, numpy as np, pandas as pd, idx_books as B
s = open(V / "idx_books.py", encoding="utf-8").read()
if b in ("neural10", "neural3"): s = s.replace('for t in "abcde"', 'for t in "pqrsu"').replace("return s.sim(x, g, start=START, cost=cost, **kw)", "return s.sim(x, g, start=START, cost=cost, dead=s.WD or 0, **kw)")
exec(compile(s.split('if __name__ == "__main__"')[0], str(V / "idx_books.py"), "exec"), B.__dict__)
days, names, f = B.BOOKS[b](); days = pd.DatetimeIndex(days); yr = days.year.values; P = {int(y): w for y, w in json.load(open(V / "data/roll_picks.json")).items()}; M = np.zeros((len(days), len(names)), bool)
for y, w in P.items():
    m = np.zeros_like(M)
    for x in w: k, _, n = x.partition(" "); m |= B.mask(days, names, [k], B.F, n=int(n) if n else None)
    M[yr == y] = m[yr == y]
mod = {"leaders10": "mysim", "leaders5": "mysim", "neural10": "sim", "neural3": "sim", "opener": "core", "events": "idx", "vote": "run2", "trend": "stress", "rescue": "stress"}[b]; S = sys.modules[mod]; out = {}
if b in ("trend", "rescue"):                                                                             # the closure reads D by reference: swap its listed flag
    sys.path.insert(0, str(D0.parent)); D = next(c.cell_contents for c in f.__closure__ if isinstance(c.cell_contents, dict) and "listed" in c.cell_contents); L0 = D["listed"].copy(); L1 = L0.astype(bool).copy(); tr = D["tr"].astype(bool)
    for j in range(tr.shape[1]):
        t = np.flatnonzero(tr[:, j])
        if len(t): 
            t = np.r_[t, tr.shape[0]]
            for i in np.flatnonzero(np.diff(t) > 60): L1[t[i] + 1:t[i + 1], j] = False
    run0 = sys.modules["book"].run
for wd in (None, .5, .9, 1.):
    if b == "vote": c = next(c.cell_contents for c in f.__closure__ if type(c.cell_contents).__name__ == "Sim"); c.L.set_wd(ctypes.c_double(.5 if wd is None else wd))
    elif b in ("trend", "rescue"): D["listed"] = L0 if wd is None else L1; S.run = (lambda *a, **k: run0(*a, **{**k, "dead": .9 if wd is None else wd}))
    else: S.WD = wd; getattr(S, "DEAD", []).clear(); getattr(S, "GONE", set()).clear()
    tag = "none" if wd is None else f"{wd}"; out[f"{tag}|base"] = f(); d = list(getattr(S, "DEAD", [])); getattr(S, "DEAD", []).clear(); getattr(S, "GONE", set()).clear(); out[f"{tag}|list"] = f(M, True); z = B.st(out[f"{tag}|base"]); q = B.st(out[f"{tag}|list"])
    print(v, b, tag, "base", {k: round(x, 2) for k, x in z.items()}, "list", {k: round(x, 2) for k, x in q.items()}, [(str(x[0]), str(x[1])[:10], round(float(x[2]), 3)) for x in d], flush=True)
pd.DataFrame(out).to_parquet(O / f"9_{v}_{b}.parquet")
