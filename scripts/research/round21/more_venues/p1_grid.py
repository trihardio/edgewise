"""Part 1. Rolling chain (72 settings, each January the best mean return over T-bills on earlier years) for each set of short venues and each cap per exchange.
Usage: p1_grid.py name ...   Saves data/c_<name>.pkl with the grid, the chain and the picks."""
import sys, time
import p1lib as pl
import pandas as pd
OLD = ("bn", "by", "hl"); SV = ("spot", "gs", "bs"); GM = OLD + ("gp", "mx")
have = [v for v, n in pl.NEW.items() if len(list((pl.D / f"fund_{n}").glob("*.parquet"))) > 50]
print(pl.load(have), have)
SETS = {"old": dict(pv=OLD), "gate": dict(pv=OLD + ("gp",)), "mexc": dict(pv=OLD + ("mx",)), "gm": dict(pv=GM), "all": dict(pv=OLD + tuple(have))}
for c in (60, 50, 40, 33, 25): SETS[f"old_cap{c}"] = dict(pv=OLD, xcap={"*": c / 100}); SETS[f"gm_cap{c}"] = dict(pv=GM, xcap={"*": c / 100})
SETS["old_binfree"] = dict(pv=OLD, xcap={"*": .33, "BIN": 9.}); SETS["gm_binfree"] = dict(pv=GM, xcap={"*": .33, "BIN": 9.})
for c in (20, 25, 40): SETS[f"old_binfree{c}"] = dict(pv=OLD, xcap={"*": c / 100, "BIN": 9.})
SETS["old_binfree_gap5"] = dict(pv=OLD, gapstop=.05, xcap={"*": .33, "BIN": 9.})
SETS["gm_gap5"] = dict(pv=GM, gapstop=.05); SETS["old_gap5"] = dict(pv=OLD, gapstop=.05); SETS["gm_cap33_gap5"] = dict(pv=GM, gapstop=.05, xcap={"*": .33})
SETS |= {k + "_2x": v | dict(mult=2) for k, v in list(SETS.items())} | {k + "_late": v | dict(lag=1) for k, v in list(SETS.items())}
for n in sys.argv[1:]:
    t = time.time(); G = pl.grid(SV, **SETS[n]); r, p = pl.chain(G); pd.to_pickle(dict(G=G, r=r, pick=p, k=SETS[n]), pl.D / f"c_{n}.pkl"); print(pl.line(n, r), "| 2027", p[2027], round(time.time() - t), "s", flush=True)
