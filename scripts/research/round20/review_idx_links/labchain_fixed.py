"""The lab's own chain code, run twice: with its 2007-14 list, and with the list transcribed by hand. Shows what the list errors did to the picks."""
import sys, pathlib
import pandas as pd, numpy as np
ME = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(ME.parent / "idx_links"), str(ME)]; sys.dont_write_bytecode = True
import msci_book as M
from chain import old_events
p = M.load("2007-01-02"); idx = p["idx"]; yr = idx.year; lab = M.events(); new = lab[lab.effective >= "2015"]
o = old_events(); o = o.assign(announce=o.effective, flow="SELL", lists=np.where(o.stdel, "st_del", "sc_del"), msci_name=o.code)
fix = pd.concat([o[["review", "announce", "effective", "msci_name", "code", "flow", "lists"]], new]).sort_values(["effective", "code"])
def tv(t, y, least=8): g = t[(yr[t.x] < y)].groupby("f").ret.mean(); return g.mean() / g.std() * len(g) ** .5 if len(g) >= least else -9
for nm, e in (("lab list", lab), ("correct list", fix)):
    V = {(w, v, h): M.book(p, e, v, w, h, wcap=.34) for w in ("all", "std") for v in (1e9, 5e9, 2e10) for h in (1, 2, 3, 5, 10)}
    pk = {y: max(V, key=lambda k: tv(V[k][1], y)) for y in range(2015, 2028)}; r = pd.concat([V[pk[y]][0][yr == y] for y in range(2015, 2027)])
    print(nm, {y: f"{k[0]} {k[1] / 1e9:.0f} h{k[2]} ({tv(V[k][1], y):.2f})" for y, k in pk.items()}); print("  ", {a: round(float(b), 2) for a, b in M.stats(r).items()}, (100 * ((1 + r).groupby(r.index.year).prod() - 1)).round(1).to_dict())
    t = V["all", 5e9, 1][1]; print("   2007-14 trades all/5bn/h1:", int((yr[t.f] < 2015).sum()), "all/1bn/h10 t to 2015:", round(tv(V["all", 1e9, 10][1], 2015), 2), "h1 t:", {f"{w}{v/1e9:.0f}": round(tv(V[w, v, 1][1], 2015), 2) for w, v in (("all", 1e9), ("all", 5e9), ("all", 2e10))})
j = p["pos"]["MNCN"]; i = idx.searchsorted(pd.Timestamp("2009-05-20")); print("MNCN 2009", dict(zip([str(d.date())[5:] for d in idx[i:i + 20]], p["R"][i:i + 20, j].round(0))))
