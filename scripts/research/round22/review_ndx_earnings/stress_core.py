"""go() and line() of stress.py, importable"""
from bk import *
last = np.flatnonzero(days <= np.datetime64("2026-02-28"))[-1]; al = allsess(2014, last=last)
def go(s, entry="o1", c=5e-4, cl=True, ex="P", qc=5e-4, ny=None):
    s = s[s.n > 0].copy(); s["d"] = np.sign(s.pm); s = s[(s.d != 0) & ~((s.d < 0) & (s.ry <= -.10))]
    e = s[entry].copy(); qe = s["q" + entry].copy()
    if ny is not None: f = ~s.nas if ny == "nyse" else np.ones(len(s), bool); e = e.where(~f, s.p931.fillna(s.p935)); qe = qe.where(~f, s.qp931)
    s["g"] = s[ex] / e - 1; s["gq"] = s.qp1600 / qe - 1; s = s.dropna(subset=["g", "gq"])
    if cl: s = s[(s.g.abs() < .6) & ((s.o1 / (s.P * s.O) - 1).abs().fillna(0) < .25)]
    s["h"] = s.d * (s.g - s.beta * s.gq); return s, book(s, cost=c, sess=al, qcost=qc)
def line(nm, s, r): x = stats(r); print(f"{nm:44s} n {len(s):5d} {1e4 * s.h.mean():+5.0f} bps win {100 * (s.h > 10e-4).mean():.0f}% | CAGR {x['cagr']} Sh {x['sharpe']} dd {x['dd']} act {x['act']} t {x['t']} green {x['green']}")
