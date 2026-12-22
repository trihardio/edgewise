"""Did an impossible price jump pay the lab? List jumps inside its trades; rerun with those names out."""
import re, pathlib
src = (pathlib.Path(__file__).parent / "compare.py").read_text().split("O, V = P")[0]; src = re.sub(r"for y in range\(2011, 2027\):\n.*\n", "", src); exec(src)
Cf = P["Cf"]; rr = np.vstack([np.zeros(Cf.shape[1]), Cf[1:] / Cf[:-1] - 1]); J = np.abs(rr) > .36; J[:a] = False
print("impossible jumps 2011 on in lab panel", int(J.sum()), "of them in universe", int((J & F["U"]).sum()))
for nm, k in (("ten", {}), ("five", dict(N=5, wmax=.4, pyr=1.))):
    r, T = go(nm, **k); hit = [(cols[x.j], str(idx[x.s])[:10], str(idx[x.out])[:10], round(float(rr[int(x.s) + 1:int(x.out) + 1, int(x.j)].max()), 2), round(float(x.pnl), 3)) for x in T.itertuples() if J[int(x.s) + 1:int(x.out) + 1, int(x.j)].any()]
    print("  trades holding through one", hit)
    bad = {h[0] for h in hit}; s2 = s & ~np.isin(cols, list(bad))[None]; go("  without those names", s=s2, **k)
    T["y"] = [idx[int(q)].year for q in T.s]; T["nm"] = [cols[int(q)] for q in T.j]
    print("  biggest trades", [(x.nm, x.y, round(float(x.pnl), 2)) for x in T.nlargest(8, "pnl").itertuples()])
