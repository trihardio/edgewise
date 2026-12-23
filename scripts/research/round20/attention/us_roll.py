"""Rolling proof for us_book.py: every January take the version(s) with the best record so far, trade them that year. Beside it: the same winners without attention, the universe, SPY, and
the attention spread (rising-attention winners minus the same winners, and minus the least-watched winners) as a hedged book."""
from lib2 import *
D = pd.read_parquet(ME / "out/us_book.parquet"); B = pd.read_parquet(ME / "out/us_book_base.parquet"); o = pd.read_parquet(ME / "data/etf_o.parquet"); spy = (o.SPY.shift(-1) / o.SPY - 1).reindex(D.index).fillna(0); cash = (o.BIL.shift(-1) / o.BIL - 1).reindex(D.index).fillna(0).clip(0, .001)
A = B.pop("ALL"); S = "2019-01-01"; show("SPY", spy[S:], 252); show("universe EW", A[S:], 252)
key = lambda k: f"{k.split()[0]} {k.split()[1]} {k.split()[4]}"; E = pd.DataFrame({k: D[k] - B[key(k)] for k in D}); ser = lambda p: (p.mean() / p.std())
def pick(M, crit, n):
    out = []
    for y in range(2019, 2027): p = M[M.index.year < y]; b = crit(p).sort_values(ascending=False).index[:n]; out.append(M.loc[M.index.year == y, b].mean(axis=1))
    return pd.concat(out)
cg = lambda p: np.log1p(p).mean()
for n in (1, 5, 20):
    x = pick(D, ser, n); show(f"rolling best Sharpe, {n}", x, 252, "us_win_roll"); x = pick(D, cg, n); show(f"rolling best return, {n}", x, 252, "us_win_roll"); w = pick(B, cg, min(n, 9)); show(f"  winners without attention, {n}", w, 252); e = pick(E, ser, n); show(f"  rolling attention minus winners {n}", e, 252, "us_win_roll")
m = D.mean(axis=1)[S:]; show("all 360 versions averaged", m, 252, "us_win_roll"); show("all winners averaged", B.mean(axis=1)[S:], 252); show("difference", (m - B.mean(axis=1)[S:]), 252)
bt = lambda x: np.cov(x, spy[x.index])[0, 1] / spy[x.index].var(); x = pick(D, cg, 5); b = bt(x); h = x - b * spy[x.index] - .0003 / 252; show(f"best return 5 minus {b:.2f} SPY", h, 252, "us_win_roll"); print("alpha t", round((h - (1 - b) * cash[x.index]).mean() / h.std() * len(h) ** .5, 2))
