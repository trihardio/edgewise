"""Covered-call funds (QYLD, RYLD) are known losers against their index: they keep the falls and sell the rises. Turn that round: short them as the hedge of a long book."""
import json, sys, numpy as np, pandas as pd
from pathlib import Path
H = Path(__file__).parent; D = H / "data"; R2 = H.parent; R0 = H.parents[1]
def yh(s):
    r = json.load(open(D / f"yh_{s}.json"))["chart"]["result"][0]; ix = pd.to_datetime(r["timestamp"], unit="s").normalize(); q = r["indicators"]
    a = pd.Series(q["adjclose"][0]["adjclose"], ix, dtype=float).dropna(); return a[~a.index.duplicated(keep="last")].pct_change()
def cb(s):
    x = pd.read_csv(D / f"cb_{s}.csv"); x.index = pd.to_datetime(x.iloc[:, 0]); return x.iloc[:, -1].astype(float).sort_index().pct_change()
def bk(p):
    x = pd.read_csv(p); return pd.Series(x.iloc[:, 1].values, pd.to_datetime(x.iloc[:, 0])).astype(float)
def st(r, bill=None):
    r = r.dropna(); ex = r - (bill.reindex(r.index).fillna(0) if bill is not None else 0); c = (1 + r).cumprod()
    return dict(cagr=(c.iloc[-1] ** (252 / len(r)) - 1) * 100, sh=ex.mean() / ex.std() * 252 ** .5, vol=r.std() * 252 ** .5 * 100, dd=(1 - c / c.cummax()).max() * 100)
BOOKS = {"fd_fresh": R2 / "us_books_2/returns_filing_drift_fresh.csv", "fd_paper": R2 / "us_books_2/returns_filing_drift_paper_base.csv", "strongest": R2 / "ndx_rotation/returns_strongest_few.csv",
 "overlooked": R2 / "nasdaq_small/returns_overlooked_results.csv", "scorecard": R0 / "round19/us_factory/returns_insider_scorecard_measured_spread.csv"}
def hedged(b, x, fee, win=252, cap=1.0, cost=.0005):
    """short x at last month's estimate of the book's beta to it (252 sessions, past only), reset monthly; fee a year on the short"""
    z = pd.concat([b, x], axis=1, keys=["b", "x"]).dropna(); be = (z.b.rolling(win, min_periods=126).cov(z.x) / z.x.rolling(win, min_periods=126).var()).clip(0, cap)
    h = be.groupby(be.index.to_period("M")).last().shift(1).reindex(z.index.to_period("M")).values; h = pd.Series(h, z.index); t = h.diff().abs().fillna(0)
    return (z.b - h * (z.x + fee / 252) - t * cost).where(h.notna()), h
if __name__ == "__main__":
    q, i, s, bill = yh("QQQ"), yh("IWM"), yh("SPY"), yh("BIL"); C = {"BXN": cb("BXN"), "BXR": cb("BXR"), "BXM": cb("BXM"), "QYLD": yh("QYLD"), "RYLD": yh("RYLD"), "XYLD": yh("XYLD")}
    print("fund against index")
    for a, b in (("BXN", q), ("QYLD", q), ("BXR", i), ("RYLD", i), ("BXM", s)):
        z = pd.concat([C[a], b], axis=1, keys=["c", "x"]).dropna(); up, dn = z[z.x > 0], z[z.x < 0]; m = z.resample("ME").apply(lambda v: (1 + v).prod() - 1); mu, md = m[m.x > .02], m[m.x < -.02]
        print(f"{a} {z.index[0].date()}: a year {st(z.c)['cagr']:.1f} v {st(z.x)['cagr']:.1f}; vol {st(z.c)['vol']:.0f} v {st(z.x)['vol']:.0f}; fall {st(z.c)['dd']:.0f} v {st(z.x)['dd']:.0f}; months up >2%: {mu.c.mean()*100:.1f} of {mu.x.mean()*100:.1f}; down >2%: {md.c.mean()*100:.1f} of {md.x.mean()*100:.1f}")
    lo = lambda a, b: a.combine_first(b)
    for nm, p in BOOKS.items():
        b = bk(p); own, cov, real = (q, C["BXN"], C["QYLD"]) if nm == "strongest" else (i, C["BXR"], C["RYLD"]); print("\n" + nm, b.index[0].date())
        rows = {"none": (b, None), "index 1.1%": hedged(b, own, .011 if own is i else .003), "cover 0%": hedged(b, cov, .0), "cover 3%": hedged(b, cov, .03), "cover 6%": hedged(b, cov, .06), "real fund 3%": hedged(b, real, .03), "index same days as fund": hedged(b[real.dropna().index[0]:], own, .011 if own is i else .003)}
        idx = rows["index 1.1%"][0].dropna().index
        for k, (r, h) in rows.items():
            r = r.reindex(idx if k not in ("real fund 3%", "index same days as fund") else rows["real fund 3%"][0].dropna().index).dropna(); o = st(r, bill)
            print(f"  {k:24s} {r.index[0].year} {o['cagr']:5.1f}% sharpe {o['sh']:.2f} vol {o['vol']:.0f} fall {o['dd']:.0f} beta {0 if h is None else h.mean():.2f} | " + " ".join(f"{y%100}:{((1+g).prod()-1)*100:.0f}" for y, g in r.groupby(r.index.year)))
