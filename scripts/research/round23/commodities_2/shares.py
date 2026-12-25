"""Goods priced first in China against the Western shares that sell them: does a rise in China over 5, 21 or 63 days lift the share against the market afterwards?
Known at the Chinese close (hours before New York opens), filled at the New York close of the same day (a full session later) and earning from the next day; beta to SPY from the last 250 days is hedged. 0.05% a side, shorts 1% a year."""
from base import *
MAP = dict(I="VALE BHP RIO CLF", RB="NUE STLD CMC SLX", HC="NUE STLD CLF X", J="HCC TECK AMR", JM="HCC TECK AMR", CU="FCX SCCO COPX TECK", AL="AA CENX", L="LYB DOW WLK", PP="LYB DOW", V="WLK", EG="DOW LYB", MA="MEOH", UR="CF NTR", SP="SUZ MERC", P="BG ADM", Y="BG ADM", M="BG ADM", LC="ALB SQM LIT", SI="TAN", PS="TAN", NI="VALE BHP")
x = pd.read_parquet(H / "data/us.parquet"); c = x[[a for a in x if a.endswith("|Close")]]; c.columns = [a.split("|")[0] for a in c]; R = c.pct_change(fill_method=None); ix = R.SPY.dropna().index; R = R.reindex(ix); m = R.SPY
cr = cn_all(ix); fx = np.log(usdcny().reindex(ix.union(usdcny().index)).ffill().reindex(ix)).diff().fillna(0)
beta = R.rolling(250, min_periods=100).cov(m).div(m.rolling(250, min_periods=100).var(), axis=0).shift(1).clip(0, 3); E = (R - beta.mul(m, axis=0)).drop(columns=["SPY", "BIL"]); names = [n for n in E if any(n in v.split() for v in MAP.values())]
E = E[names]; v = E.ewm(halflife=40, min_periods=60).std() * ANN; print("shares", len(names), "goods", [k for k in MAP if k in cr])
def sig(n, rel=False):
    s = cr.sub(fx, axis=0).rolling(n, min_periods=max(1, n * 3 // 4)).sum(); s = (s / s.abs().rolling(250, min_periods=150).mean().shift(1)).clip(-2, 2)
    f = pd.DataFrame({a: pd.concat([s[g] for g, l in MAP.items() if a in l.split() and g in s], axis=1).mean(axis=1) for a in names}).where(E.notna())
    if rel: o = E.rolling(n, min_periods=max(1, n * 3 // 4)).sum(); f = f - (o / o.abs().rolling(250, min_periods=150).mean().shift(1)).clip(-2, 2).shift(1)          # less the share's own move
    return f
def bk(f, lag=1, smooth=5):
    W = (f / v).fillna(0); W = W.div(W.abs().sum(axis=1).rolling(60, min_periods=1).mean().shift(1).clip(lower=1e-9), axis=0).fillna(0).clip(-.3, .3).rolling(smooth, min_periods=1).mean(); h = W.shift(lag).fillna(0)
    g = lambda k: (h * E.fillna(0)).sum(axis=1) - k * h.diff().abs().sum(axis=1) * .0006 - k * h.clip(upper=0).abs().sum(axis=1) * .01 / 252; return g(1), g(2), h
from lead import log
print(" " * 42, "05-11  12-17  18-24Q1  since  all   2x")
for rel in (False, True):
    for n in (1, 5, 21, 63, 126):
        for lag in (1, 2):
            if lag == 2 and n > 5: continue
            y, y2, h = bk(sig(n, rel), lag, 1 if n == 1 else 5); y = live(y); nm = f"{'less own move' if rel else 'China move'} {n} days, fill lag {lag}"; print(f"{nm:42s}", *[f"{sr(y[a:b]):6.2f}" for a, b in (("2005", "2011"), ("2012", "2017"), ("2018", "2024-03"), ("2024-04", "2026"), ("2005", "2026"))], f"{sr(y2[y.index[0]:]):6.2f}"); log("shares", nm, y, y2)
