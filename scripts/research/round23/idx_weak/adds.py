"""What a book of this lab adds to the six books (round 22's portfolio lab, its own rules and simulator, read only). adds.py: reads data/overlay.parquet and any data/cand_*.parquet (columns <name>, <name>_x2, rupiah returns)."""
import sys, pathlib; sys.dont_write_bytecode = True
ME = pathlib.Path(__file__).resolve().parent; RR = ME.parents[1]; sys.path.insert(0, str(RR / "round22/portfolio"))
import warnings; warnings.filterwarnings("ignore")
import pandas as pd, numpy as np, mix22 as M
from mix22 import *
def judge(books, h=.5, menus=None, fcs=(1., 2.)):
    """books: {name: (1x rupiah or dollar returns by session, 2x returns, currency)}. menus: {label: menu}; default = the six plus each book, and each book in place of Neural Three."""
    R, R2, T, D = data(); f = fx().pct_change()
    for n, (a, b, cur) in books.items():
        for X, v in ((R, a), (R2, b)):
            s = day(pd.DataFrame(dict(d=v.index.astype(str), r=v.to_numpy()))); X[n] = ((1 + s) * (1 + f.reindex(s.index).fillna(0)) - 1 if cur == "IDR" else s).reindex(X.index)
        M.ALL[n] = (None, "id", 0, h, None, 0, None, cur, "now"); M.PL[n] = "id"; M.G[n] = 0.; M.WHEN[n] = "now"
    T = pd.concat([T, plan(R, list(books))]); T["x2"] = (np.log1p(R.loc[:END, T.index]).mean() - np.log1p(R2.loc[:END, T.index]).mean()) * 365; D = dense(R, [n for n in M.ALL if n in R])
    print((T.loc[list(books) + ["vote_new1", "three_new"], ["years", "mean", "vol", "a", "b", "plan", "x2"]] * [1, 100, 100, 100, 100, 100, 100]).round(1).to_string())
    W = R["2015":END].rolling(5).sum().iloc[::5]; print("weekly correlation with the six\n", W[list(books) + N6].corr().loc[list(books), N6].round(2).to_string())
    menus = menus or {f"six + {n}": N6 + [n] for n in books} | {f"{n} for Neural Three": [x if x != "three_new" else n for x in N6] for n in books}
    for fc in fcs:
        b = row(R, R2, D, T, "six", N6, fc=fc); print(f"--- crypto {fc:.0f}x  six: tested {b['yr']} fall {b['dd']} 2x {b['x2']} plan {b['plan']} bad {b['bad']}", flush=True)
        for n, m in menus.items(): r = row(R, R2, D, T, n, m, fc=fc); g = gain(r["x"], b["x"]); print(f"{n:34s} tested {r['yr']} sr {r['sr']} fall {r['dd']} 2x {r['x2']} plan {r['plan']} bad {r['bad']} ADDED {added(r, b):+.1f} | tested gain at equal swings {g['gain']:+.1f} ({g['glo']:+.1f} to {g['ghi']:+.1f}) t {g['t']}", flush=True)
if __name__ == "__main__":
    o = pd.read_parquet(ME / "data/overlay.parquet"); half = lambda s: (o["vote" + s] + o["rec" + s]) / 2
    judge({"rec": (o.rec["2011":], o.rec_x2["2011":], "IDR"), "halfhalf": (half("")["2011":], half("_x2")["2011":], "IDR")},
          menus={"six + rec": N6 + ["rec"], "rec for Neural Three": [x if x != "three_new" else "rec" for x in N6], "rec for Vote": [x if x != "vote_new1" else "rec" for x in N6]})
