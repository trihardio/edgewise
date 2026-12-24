"""The chain's trades under other fills, costs and filters. Reads data/tr.parquet"""
from bk import *
S = pd.read_parquet(W / "tr.parquet"); last = np.flatnonzero(days <= np.datetime64("2026-02-28"))[-1]; al = allsess(2014, last=last); base = S[S.have & np.isin(month[S.t], list(RM)) & (S.t <= last) & (S.yr >= 2014)]
def go(s, entry="o1", c=5e-4, cl=True, ex="P", qc=5e-4, ny=None):
    s = s[s.n > 0].copy(); s["d"] = np.sign(s.pm); s = s[(s.d != 0) & ~((s.d < 0) & (s.ry <= -.10))]
    e = s[entry].copy(); qe = s["q" + entry].copy()
    if ny is not None: f = ~s.nas if ny == "nyse" else np.ones(len(s), bool); e = e.where(~f, s.p931.fillna(s.p935)); qe = qe.where(~f, s.qp931)
    s["g"] = s[ex] / e - 1; s["gq"] = s.qp1600 / qe - 1; s = s.dropna(subset=["g", "gq"])
    if cl: s = s[(s.g.abs() < .6) & ((s.o1 / (s.P * s.O) - 1).abs().fillna(0) < .25)]
    s["h"] = s.d * (s.g - s.beta * s.gq); return s, book(s, cost=c, sess=al, qcost=qc)
def line(nm, s, r): x = stats(r); print(f"{nm:44s} n {len(s):5d} {1e4 * s.h.mean():+5.0f} bps win {100 * (s.h > 10e-4).mean():.0f}% | CAGR {x['cagr']} Sh {x['sharpe']} dd {x['dd']} act {x['act']} t {x['t']} green {x['green']}")
c = base[base.pick]; s, r = go(c); line("CHAIN first print, 10 bps", s, r); print(years(r)); r.to_frame("ret").assign(date=days[r.index]).set_index("date").to_csv(W.parent / "returns_echo_rebuild.csv")
for nm, k in {"2x costs": dict(c=1e-3, qc=1e-3), "09:31 at 10 bps": dict(entry="p931"), "09:31 at 20 bps": dict(entry="p931", c=1e-3), "09:35 at 20 bps": dict(entry="p935", c=1e-3), "NYSE at 09:31, Nasdaq first print": dict(ny="nyse"), "all at 09:31 (missing = 09:35)": dict(ny="all"), "no data filter": dict(cl=False), "2x, NYSE 09:31": dict(c=1e-3, qc=1e-3, ny="nyse")}.items(): line(nm, *go(c, **k))
for nm, m in {"plain 2.5 <50m": (base.ap > 2.5) & (base.dv < 5e7), "plain 2 <100m": base.ap > 2, "own report in last 20 sessions": c.pick & (c.since < 20), "not in last 20": c.pick & (c.since >= 20)}.items(): q, x = go(base[m] if len(m) == len(base) else c[m]); line(nm, q, x); print("   ", years(x)) if nm.startswith("plain") else None
y, _ = go(c, cl=False); z, _ = go(c); d = y[~y.index.isin(z.index)]; print("rows the data filter removes:", len(d)); print(d.assign(day=days[d.t])[["day", "i", "d", "pm", "pc", "o1", "P", "O", "g"]].round(3).head(8).to_string())
own = np.sign(s.pm) * (s.o1 / s.pc - 1 - s.beta * 0) / s.sd
for a, b_ in ((-99, -.5), (-.5, -.05), (-.05, .05), (.05, .5), (.5, 1), (1, 99)): m = own.between(a, b_); print(f"own gap in signal direction {a} to {b_} sd: n {m.sum()}, {1e4 * s.h[m].mean():+.0f} bps")
print("first print equal to yesterday's close to the cent:", (abs(s.o1 - s.pc) < .005).mean(), "->", 1e4 * s.h[abs(s.o1 - s.pc) < .005].mean())
yo = s.P * s.O; dd = s.d * (yo / s.o1 - 1); print("Yahoo open against first print, signal direction, bps: mean %.1f median %.1f, differs %.2f; NYSE %.1f Nasdaq %.1f" % (1e4 * dd[abs(dd) < .05].mean(), 1e4 * dd.median(), (abs(dd) > 1e-4).mean(), 1e4 * dd[~s.nas & (abs(dd) < .05)].mean(), 1e4 * dd[s.nas & (abs(dd) < .05)].mean()))
for nm, m in {"NYSE": ~s.nas, "Nasdaq": s.nas}.items(): x = s[m]; m1 = x.d * (x.p931 / x.o1 - 1); print(nm, "first minute in signal direction", round(1e4 * m1.mean(), 1), "bps; then to the close", round(1e4 * (x.d * (x.P / x.p931 - 1 - x.beta * (x.qp1600 / x.qp931 - 1))).mean(), 1), "no 09:31-09:50 trade", x.p931.isna().mean().round(3), "first minute without a trade", (x.ko > 570).mean().round(3))
k = np.sort(r.values)[::-1]; print("without the 10 best days", round(100 * (np.prod(1 + np.where(np.isin(r.values, k[:10]), 0, r.values)) ** (252 / len(r)) - 1), 1), "largest share of one name", (s.groupby("i").h.sum().max() / s.h.sum()).round(3), "names", s.i.nunique())
