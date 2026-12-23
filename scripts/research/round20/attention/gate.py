"""Would earlier data alone have left Korea out? Each January: Sharpe, on all earlier days, of (a) the average of all versions, (b) the five that would be chosen; a market is traded only while (a) is positive."""
import sys, io, contextlib; sys.dont_write_bytecode = True
with contextlib.redirect_stdout(io.StringIO()): from combo import *
G = {"idx": nz(pd.read_parquet(ME / "out/idx3.parquet")), "coin": nz(pd.read_parquet(ME / "out/coin6.parquet")), "us": nz(pd.read_parquet(ME / "out/us_book.parquet")), "kr": nz(pd.read_parquet(ME / "out/kr1.parquet"))}; ann = dict(idx=245, coin=365, us=252, kr=246)
print("first days", {k: str(v.index[0].date()) for k, v in G.items()}); on = {}
for y in range(2019, 2027):
    r = {}
    for k, M in G.items():
        p = M[M.index.year < y]; m = p.mean(axis=1)
        if len(p) > 250: r[k] = round(float(ser(m) * ann[k] ** .5), 2)
    on[y] = r; print(y, r)
def join_g(W, rule):
    first = W.index.to_series().groupby(W.index.to_period("M")).first(); v = W.rolling(126, min_periods=60).std().shift(1); t = (1 / v).where(W.notna())
    for y in range(2019, 2027):
        for k in W:
            if not rule(on[y].get(k, 0)): t.loc[t.index.year == y, k] = np.nan
    t = t.div(t.sum(axis=1), axis=0).fillna(0); w = pd.DataFrame(np.nan, W.index, W.columns); w.loc[first] = t.loc[first]; w = w.ffill().fillna(0); return (w * W.fillna(0)).sum(axis=1) - w.diff().abs().sum(axis=1).fillna(0) * .001, w
for nm, rule in (("average of all versions positive so far", lambda s: s > 0), ("Sharpe above 0.3 so far", lambda s: s > .3)):
    x, w = join_g(A, rule); show(nm, x["2019-04":], 261, "watched_gate"); print("   weights", w.groupby(w.index.year).mean().round(2).to_dict("index"))
