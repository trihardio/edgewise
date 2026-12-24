"""Second model: target in units of the stock's own ATR, fitted on the liquid part, more facts (all known at 09:30). Walk-forward by year. -> data/pred2.parquet"""
import numpy as np, pandas as pd
from pathlib import Path
from model import gram, stack
D = Path(__file__).resolve().parent / "data"
F = ["xg", "ga", "atr", "adv", "raw", "r5", "r20", "prv", "pday", "pret", "hh", "sgap", "io5", "io20", "on20", "io60", "on60", "io250", "on250", "clv", "gap1", "mg", "hg", "m20", "mv", "mio5"]
Q = [.01, .03, .1, .2, .35, .5, .65, .8, .9, .97, .99, .997]; k = len(Q) + 2
def load(y):
    x = pd.read_parquet(D / "panel.parquet", filters=[("d", ">=", pd.Timestamp(y, 1, 1)), ("d", "<=", pd.Timestamp(y, 12, 31))])
    x["xg"] = x.gap - x.sgap; x["ga"] = x.xg / x.atr; x["oc"] = x.c / x.o - 1 - x.sday
    return x[(x.raw >= 5) & (x.oc.abs() < 1) & (x.gap.abs() < 3) & (x.n > 60) & (x.adv >= 3e7) & (x.atr > 0)].reset_index(drop=True)
def design(x, E):
    B = {}
    for f in F: v = x[f].values.astype("float64"); b = np.searchsorted(E[f], v) + 1; b[~np.isfinite(v)] = 0; B[f] = b
    c5 = lambda f, cuts: np.searchsorted(cuts, B[f]); dow = x.d.dt.dayofweek.values; dom = x.d.dt.day.values
    news = np.where(x.er.values, 2, np.where(x.k8.values > 0, 1, 0)); g = c5("ga", [2, 3, 4, 10, 11, 12, 13]); pv = c5("prv", [6, 10, 11, 12, 13]); pd5 = c5("pday", [3, 5, 9, 11, 12]); r = c5("r5", [3, 5, 9, 11, 12]); at = c5("atr", [5, 8, 10, 12]); sg = c5("sgap", [3, 5, 9, 11]); io = c5("io60", [3, 5, 9, 11]); av = c5("adv", [6, 9, 11])
    X = [(B[f], k) for f in F] + [(dow, 5), (np.minimum((dom - 1) // 5, 5), 6), (x.erl.values.astype(int), 4), (news * 8 + g, 24), (pv * 6 + pd5, 36), (g * 6 + pd5, 48), (g * 6 + r, 48), (g * 5 + at, 40), (g * 5 + sg, 40), (sg * 5 + at, 25), (pv * 8 + g, 48), (g * 5 + io, 40), (at * 5 + io, 25), (g * 4 + av, 32), (at * 4 + av, 20), (dow * 5 + at, 25)]
    return stack(X, len(x))
if __name__ == "__main__":
    e = pd.concat([load(y)[F] for y in (2010, 2011, 2012)]); E = {f: np.unique(np.nanquantile(e[f], Q)) for f in F}; del e; A = B0 = None; out = []; nn = 0
    for y in range(2010, 2027):
        x = load(y); idx, p = design(x, E); u = np.clip(x.oc.values / np.clip(x.atr.values, .005, .5), -3, 3); w = np.ones(len(x))
        if y >= 2013: be = np.linalg.solve(A + np.eye(p) * 300, B0); x["pu"] = be[idx].sum(1).astype("float32"); out.append(x[["sym", "d", "pu", "oc", "o", "h", "l", "c", "pc", "no", "xg", "ga", "atr", "adv", "raw", "prv", "pret", "pday", "plow", "r5", "r20", "er", "k8", "sgap", "sday", "qgap", "qday", "rv"]])
        a, b = gram(idx, p, u, w); A = a if A is None else A + a; B0 = b if B0 is None else B0 + b; print(y, len(x), flush=True)
    pd.concat(out).to_parquet(D / "pred2.parquet")
