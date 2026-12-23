"""Is the tide more than trend? Two-by-two of tide and market trend on the equal-weight market, the 50 biggest, and the flow x momentum book; by year too."""
import numpy as np, pandas as pd, panel, lib
from t1 import *
F, M, u = ingredients(); ew = (1+m["mkt"]).cumprod(); mom40 = ew/ew.shift(40)-1; b50 = ((C > C.rolling(50).mean()) & u).sum(axis=1)/u.sum(axis=1); bk = lib.book(m, F*M, n=10, every=20, start="2020-08-03")[0]
T = (tide > .6).shift(2).fillna(False).astype(bool)
for nm, tr in {"mom40>0": mom40 > 0, "ew>ma50": ew > ew.rolling(50).mean(), "breadth50>.5": b50 > .5}.items():
    t2 = tr.shift(2).fillna(False).astype(bool); row = []
    for b in (m["mkt"], bk):
        b = b["2020-08-03":]; a, c = T.reindex(b.index), t2.reindex(b.index); row += [f"{(b[(a == i) & (c == j)].mean()*24400):+.0f}% ({((a == i) & (c == j)).mean():.2f})" for i in (True, False) for j in (True, False)]
    print(nm, "| EW tide+trend, tide only, trend only, neither:", row[:4], "| book:", row[4:])
y = lib.fwd(m, 20).where(u).clip(-.9, 2).mean(axis=1); X = pd.DataFrame(dict(tide=tide-.5, mom=mom40.rolling(500, min_periods=120).rank(pct=True)-.5, br=b50-.5))["2020-08":]; q = pd.concat([X, y.rename("y")], axis=1).dropna(); 
for o in range(0, 20, 5):
    h = q.iloc[o::20]; A = np.c_[np.ones(len(h)), h[["tide", "mom", "br"]]]; b, *_ = np.linalg.lstsq(A, h.y, rcond=None); e = h.y-A@b; se = np.sqrt(np.diag(np.linalg.inv(A.T@A))*e.var()); print("off", o, len(h), "coef tide/mom/breadth", (b[1:]*100).round(1), "t", (b[1:]/se[1:]).round(1))
on = T["2020-08-03":]; print("tide on share by year", on.groupby(on.index.year).mean().round(2).to_dict()); print("EW while on / off, by year, % a year"); g = m["mkt"]["2020-08-03":]; print(pd.DataFrame({"on": g[on].groupby(g[on].index.year).mean()*24400, "off": g[~on].groupby(g[~on].index.year).mean()*24400}).round(0).T.to_string()); print("now", tide.tail(3).round(2).to_dict())
lib.log("map", "s12 tide vs trend", "2x2 and regression", "see out/s12.txt")
