"""The lab's own engine with one repair at a time: money tied up capped at 100%, then December bars for the coins it stopped fetching.
The lab's files are read, never written: eng.py is loaded as text and changed in memory."""
import pickle
import sys
import types

sys.dont_write_bytecode = True
C = "scripts/research/round20/carry/"
sys.path.insert(0, C)
import numpy as np
import pandas as pd

src = open(C + "eng.py").read().replace("Path(__file__).resolve().parent", f'Path("{C}").resolve()')
old = """        used = (w * cap).sum()
        can = A["ok"][d]"""
assert src.count(old) == 1
src = src.replace(old, """        used = (w * cap).sum()
        if CAPPED and used > gross:
            cut = 1 - gross / used
            r -= (w * side).sum() * cut
            w = w * (1 - cut)
            used = gross
        can = A["ok"][d]""")
E = types.ModuleType("eng")
exec(compile(src, "eng_capped", "exec"), E.__dict__)
sys.modules["eng"] = E
import roll                                                               # noqa: E402  (uses the module above)

O = "scripts/research/round20/review_carry/data/"
pick = roll.chain(pickle.load(open(C + "data/grid.pkl", "rb")))[1]
tb = E.tbill()


def go(name, sigs, repick=False, **k):
    A = roll.arrays()
    if repick:
        out = roll.grid(A, ("bn", "by", "hl"), **k)
        x, p = roll.chain(out)
        print("   picks", p)
        d = pd.Series({g: ((1 + v[0]["2026-12":]).prod() - 1) * 100 for g, v in out.items()})
        print("   December 2026 over the 96 settings: min %.2f median %.2f max %.2f" % (d.min(), d.median(), d.max()))
    else:
        r = []
        for y, (s, sl, h, l, sw) in pick.items():
            r.append(E.run(A, E.lay(A, sigs[s]), tb, "2020-03-01", "2026-12-21", slots=sl, hold=h, leave=l, swap=sw, **k)[0][str(y)])
        x = pd.concat(r)
    print(f"{name:42s}", list(E.stats(x, tb).values()), list(E.years(x).values()), "ex21", E.stats(x["2022":], tb), "25-26", E.stats(x["2025":], tb), "Dec %.2f" % (((1 + x["2026-12":]).prod() - 1) * 100), flush=True)
    return x


def sg():
    V = ("bn", "by", "hl")
    return {"s7": E.simple(V, 7), "s14": E.simple(V, 14), "v30": E.fit_predict(list(V), 30)[0]}


E.CAPPED = False
go("lab as is", sg())
E.CAPPED = True
go("money capped at 100%", sg())
go("money capped, 2x costs", sg(), k=2)
for (v, f), x in pd.read_pickle(O + "dec_patch.pkl").items():
    E._c[v, f] = E.P(v, f).astype(float).combine_first(x.reindex(E.IDX))[list(E.P(v, f).columns)]
go("capped and December filled, same picks", sg())
x = go("capped, December filled, picks redone", None, repick=True)
x.to_pickle(O + "chain_lab_fixed.pkl")
