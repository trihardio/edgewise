"""Books of small US companies: no hedge, the index short all day and night, or the index short only from the open to the close (a session that pays nothing). Same books, same days."""
from t07_cover import *
import duckdb
U = R0 / "round19/us_factory/data"
def ses(s):
    """open-to-close return of the fund (raw prices, both prints of one day)"""
    x = duckdb.sql(f"select d,o,c from '{U}/yh.parquet' where sym='{s}' and d>='2009-06-01' order by d").df().drop_duplicates("d").set_index("d"); x.index = pd.to_datetime(x.index); return x.c / x.o - 1
def dayhedge(b, full, day, side=1e-4, win=252, cap=1.0, mult=1.0):
    """short `mult` x beta of the index at the open, bought back at the close, every session; side = cost of one trade; no overnight borrow"""
    z = pd.concat([b, full, day], axis=1, keys=["b", "x", "d"]).dropna(); be = (z.b.rolling(win, min_periods=126).cov(z.x) / z.x.rolling(win, min_periods=126).var()).clip(0, cap)
    h = be.groupby(be.index.to_period("M")).last().shift(1).reindex(z.index.to_period("M")).values; h = pd.Series(h, z.index) * mult; return (z.b - h * (z.d + 2 * side)).where(h.notna()), h
if __name__ == "__main__":
    q, i, bill = yh("QQQ"), yh("IWM"), yh("BIL"); D_ = {"IWM": ses("IWM"), "QQQ": ses("QQQ")}
    for nm, p in BOOKS.items():
        b = bk(p); s = "QQQ" if nm == "strongest" else "IWM"; x = q if s == "QQQ" else i; a, h = hedged(b, x, .011 if s == "IWM" else .003); ix = a.dropna().index; print("\n" + nm, "beta used", round(h.mean(), 2))
        for k, r in {"no hedge": b, "short day and night": a, "day only, 1bp a side": dayhedge(b, x, D_[s])[0], "day only, 2bp a side": dayhedge(b, x, D_[s], 2e-4)[0], "day only 1.5x beta": dayhedge(b, x, D_[s], mult=1.5)[0], "night only short": 2 * 0 + (b - h * (((1 + x) / (1 + D_[s]) - 1).reindex(b.index) + 2e-4))}.items():
            r = r.reindex(ix).dropna(); o = st(r, bill); print(f"  {k:22s} {o['cagr']:5.1f}% sharpe {o['sh']:.2f} vol {o['vol']:.0f} fall {o['dd']:.0f} | at 15% vol {o['cagr']*0+ (r*15/o['vol']).mean()*25200:.1f} | " + " ".join(f"{y%100}:{((1+g).prod()-1)*100:.0f}" for y, g in r.groupby(r.index.year)))
