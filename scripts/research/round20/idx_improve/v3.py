"""How much of the vote book's fall is the market? First with the IHSG itself as a free hedge, to see whether a real one is worth building. And the event book."""
from vote import *; S = "13 hedge"; f = lambda t, W, **k: fin(W, tag=t, S=S, **k)
W = .5 * votes("L", 40) + .5 * votes("N", 30); r, t, i = run([], W=W, rate=RP, minw=.02, full=True); X = pd.Series(m("X"), IDX).pct_change().reindex(r.index).fillna(0); ew = pd.Series(np.nan_to_num(fact("ewr")), IDX).reindex(r.index); r, X, ew, inv = r["2011":], X["2011":], ew["2011":], i.inv["2011":]
print("beta to IHSG", round(r.cov(X) / X.var(), 2), "to equal-weight", round(r.cov(ew) / ew.var(), 2), "corr", round(r.corr(X), 2), round(r.corr(ew), 2)); show("votes", r)
for h in (.25, .5, .75): show(f"less {h} x invested x IHSG", r - h * inv.shift(1).fillna(0) * X)
x3 = X.rolling(50).mean().shift(1) < 0; show("less .75 when IHSG 50d mean return < 0", r - .75 * inv.shift(1).fillna(0) * X * x3); br = pd.Series(BR, IDX).reindex(r.index).shift(1); show("less .75 when breadth<.4", r - .75 * inv.shift(1).fillna(0) * X * (br < .4)); show("less .75 when breadth<.5", r - .75 * inv.shift(1).fillna(0) * X * (br < .5)); show("IHSG", X)
