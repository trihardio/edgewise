"""8-Ks in which a company says it raises its guidance (five phrase sets of SEC full-text search), cap $30m to $2bn, first fill after the SEC accepted it: that session's open, else the first printed close within 3 sessions -> data/raise.parquet"""
from ph import *
import book22 as K
q = hits("guideup+guideup2+gup3+gup4"); q = q.sort_values(["j", "k", "et"]).drop_duplicates(["j", "k"]); q["since"] = q.k - q.groupby("j").k.shift(1); q["since"] = q.since.fillna(9999)
m = np.array([MC[k - 1, j] for j, k in zip(q.j, q.k)]); q = q[(m >= 3e7) & (m < 2e9)]; e = features(q[["j", "k", "items", "since", "an", "et"]], (1, 5, 21, 42, 63, 84, 126)); e["hs"] = K.spread(e.j.values, e.ent.values, e.mc.values); e["io"] = e.isopen; e["er"] = e["items"].fillna("").str.contains("2.02", regex=False)
fl = pd.read_parquet(W / "flags.parquet"); e.to_parquet(W / "raise.parquet"); print(len(e), e.y.value_counts().sort_index().to_dict(), "with earnings", e.er.mean().round(2), "open fill", e.io.mean().round(2))
t = e[(e.p >= 2) & (e.hs < .015)]
def row(nm, u): print(f"{nm:26s} n{len(u):5d}", " ".join("%d:%.1f(%.1f)" % (h, 100 * cm(u[f"x{h}"], u.k)[0], cm(u[f"x{h}"], u.k)[1]) for h in (5, 21, 42, 63, 84, 126)), "med63 %.1f win %.0f" % (100 * u.x63.median(), 100 * (u.x63 > 0).mean()))
for b, lo, hi in (("30-150m", 3e7, 1.5e8), ("150-300m", 1.5e8, 3e8), ("300-600m", 3e8, 6e8), ("600m-1bn", 6e8, 1e9), ("1-2bn", 1e9, 2e9)): row(b, t[(t.mc >= lo) & (t.mc < hi)])
s = t[t.mc < 1e9]
for n, u in (("first in 63 sessions", s.since > 63), ("again within 63", s.since <= 63), ("with earnings", s.er), ("without earnings", ~s.er), ("gap < 0", s.gap < 0), ("gap 0-5%", s.gap.between(0, .05)), ("gap 5-15%", s.gap.between(.05, .15)), ("gap > 15%", s.gap > .15), ("m126 < -20%", s.m126 < -.2), ("m126 -20 to +20%", s.m126.between(-.2, .2)), ("m126 > 20%", s.m126 > .2), ("near high (5%)", s.hi52 > -.05), ("far from high (30%)", s.hi52 < -.3), ("turnover < $0.5m", s.dv20 < 5e5), ("turnover 0.5-3m", s.dv20.between(5e5, 3e6)), ("turnover > 3m", s.dv20 > 3e6), ("Yahoo", s.io), ("dead or SEC price", ~s.io)): row(n, s[u])
print("x63 by year", {int(y): (round(100 * float(v.x63.clip(-1, 3).mean()), 1), len(v)) for y, v in s.groupby("y")})
