# ruff: noqa  (exploratory research script, kept as the record of what was tested; see RESEARCH_LOG.md)
import sys, yaml; sys.path.insert(0, sys.argv[1])
from research_common import *
p, f, lab = load()
liq = f["liquid"]; idx = liq.index; ism = is_mask(idx)
o, h, l, c, v = p["open"], p["high"], p["low"], p["close"], p["volume"]
o1, h1, l1, c1 = o.shift(-1), h.shift(-1), l.shift(-1), c.shift(-1)
gap1, o2c1 = o1/c - 1, c1/o1 - 1
# 1. index vs equal-weight
out = data.outside(); jk = out[out.symbol=="^JKSE"].set_index("date")["close"]; jk.index = pd.DatetimeIndex(jk.index)
a, b = jk[jk.index>=IS_START].iloc[0], jk[jk.index<=IS_END].iloc[-1]
print(f"IHSG {IS_START}: {a:.0f} -> {IS_END}: {b:.0f}  ({(b/a-1)*100:+.1f}%)  | OOS end {jk.iloc[-1]:.0f} ({(jk.iloc[-1]/b-1)*100:+.1f}%)")
ew = f["ret1"].where(liq.shift(1).fillna(False))[ism].mean(axis=1)
print(f"equal-weight liquid c2c: mean/day {ew.mean()*100:+.3f}%  compounded {((1+ew).prod()-1)*100:+.1f}% over IS")
shares = pd.Series({u["ticker"]: u["market_cap"] for u in data.universe()}) / c.ffill().iloc[-1]
cap = c * shares
capr = cap.where(f["value20"] >= 2e9).rank(axis=1, ascending=False)
top50 = capr <= 50
ew50 = f["ret1"].where(top50.shift(1).fillna(False))[ism].mean(axis=1)
print(f"equal-weight top-50 by (price x today's shares): mean/day {ew50.mean()*100:+.3f}% compounded {((1+ew50).prod()-1)*100:+.1f}%")
for nm, m in (("liquid", liq), ("top50cap", top50)):
    x = o2c1.where(m)[ism].stack().dropna(); g = gap1.where(m)[ism].stack().dropna()
    print(f"{nm}: o2c mean {x.mean()*100:+.3f}% med {x.median()*100:+.3f}% | gap mean {g.mean()*100:+.3f}% med {g.median()*100:+.3f}%")
# 2. impossible moves (data errors / corporate actions)
r1 = f["ret1"].where(liq)[ism].stack().dropna()
print(f"ret1 liquid: |>35%| {int((r1.abs()>0.351).sum())}  <-26% {int((r1<-0.26).sum())}  n {len(r1)}")
# 3. gap-down audit
ev = pd.DataFrame({"gap": gap1.where(liq)[ism].stack(), "o2c": o2c1[ism].stack(), "l2o": (l1/o1-1)[ism].stack(), "h2o": (h1/o1-1)[ism].stack(), "c": c[ism].stack(), "o1": o1[ism].stack(), "h1": h1[ism].stack(), "l1": l1[ism].stack(), "c1": c1[ism].stack(), "v1": v.shift(-1)[ism].stack()}).dropna()
g5 = ev[ev.gap <= -0.03]
print(f"\ngap<=-3% events: {len(g5)}  o2c quantiles: " + " ".join(f"{q:.0%}:{g5.o2c.quantile(q)*100:+.1f}" for q in (.05,.25,.5,.75,.9,.95,.99)))
print("gap distribution: " + " ".join(f"{q:.0%}:{g5.gap.quantile(q)*100:+.1f}" for q in (.01,.05,.25,.5)))
print("share with gap < -10%:", f"{100*(g5.gap < -0.10).mean():.1f}%", "| o2c mean by gap bucket:")
for a_, b_ in ((-1,-.25),(-.25,-.15),(-.15,-.10),(-.10,-.07),(-.07,-.05),(-.05,-.03)):
    s = g5[(g5.gap>a_)&(g5.gap<=b_)]; print(f"   gap ({a_:.0%},{b_:.0%}]: n {len(s):4d} o2c mean {s.o2c.mean()*100:+.2f}% med {s.o2c.median()*100:+.2f}% win {100*(s.o2c>0).mean():.0f}%  zero-range {100*(s.h1==s.l1).mean():.0f}%")
print("\ntop 14 o2c in gap<=-3% set:")
t = g5.sort_values("o2c", ascending=False).head(14)
for (d, s), r in t.iterrows(): print(f"  {str(d.date())} next-day {s:5s} prevC {r.c:8.0f} O {r.o1:8.0f} H {r.h1:8.0f} L {r.l1:8.0f} C {r.c1:8.0f} gap {r.gap*100:+6.1f}% o2c {r.o2c*100:+6.1f}% vol {r.v1:,.0f}")
# without the top 1% winners
cut = g5.o2c.quantile(.99); print(f"\nmean o2c all {g5.o2c.mean()*100:+.2f}% | without top 1% {g5[g5.o2c<cut].o2c.mean()*100:+.2f}% | without top 5% {g5[g5.o2c<g5.o2c.quantile(.95)].o2c.mean()*100:+.2f}%")
