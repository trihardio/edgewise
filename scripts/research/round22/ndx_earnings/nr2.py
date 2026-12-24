"""Reads nr.parquet: is the fade of rises without news real? Size, look-back, holding time, other filings, data source, outliers, years."""
from lab import *
r = pd.read_parquet(D / "nr.parquet"); r["z5"] = (r.r5 - r.p5) / r.sd / 2.24; r["z1"] = (r.r1 - r.p1) / r.sd; r["z3"] = (r.r3 - r.p3) / r.sd / 1.73; r["z10"] = (r.r10 - r.p10) / r.sd / 3.16; r["z21"] = (r.r21 - r.p21) / r.sd / 4.58; b2 = r.mc >= 2e9; q0 = (r.rep5 == 0) & (r.prep < .1)
def ln(lab, m, hs=("f1", "f3", "f5", "f10", "f21")):
    v = r[m]; o = []
    for h in hs: n = int(h[1:]); a = tstat(v[h].clip(-.4, .4), v.t // n); o.append("%s %+.0f(%.1f)" % (h, 1e4 * a[0], a[1]))
    x = v.f5.dropna(); print(f"{lab:44s} n {len(v):6d} d {v.t.nunique():4d}", " ".join(o), "| f5 median %+.0f trimmed %+.0f down %.0f%% late %+.0f" % (1e4 * x.median(), 1e4 * x[(x > x.quantile(.01)) & (x < x.quantile(.99))].mean(), 100 * (x < 0).mean(), 1e4 * v[v.y >= 2020].f5.clip(-.4, .4).mean()), flush=True)
ALL = r.q % 10 == r.t % 10
for un, u in (("nas", r.nas & b2), ("nyse", ~r.nas & b2)):
    ln(un + " base (random tenth)", u & ALL)
    for z in ("z1", "z3", "z5", "z10", "z21"): ln(f"{un} no report, {z} > 2", u & q0 & (r[z] > 2))
    ln(un + " z5>2 and own report", u & (r.rep5 > 0) & (r.z5 > 2)); ln(un + " z5>2 no report, no 8-K at all", u & q0 & (r.z5 > 2) & (r.n8 == 0)); ln(un + " z5>2 no report, other 8-K", u & q0 & (r.z5 > 2) & (r.n8 > 0)); ln(un + " z5>2 no report 21 sessions", u & q0 & (r.z5 > 2) & (r.rep21 == 0)); ln(un + " z5>3", u & q0 & (r.z5 > 3) & (r.n8 == 0)); ln(un + " z5>2 report due in 6", u & q0 & (r.z5 > 2) & (r.toe <= 6)); ln(un + " z5>2 report far", u & q0 & (r.z5 > 2) & (r.toe > 10))
    ln(un + " z5<-2 no report", u & q0 & (r.z5 < -2)); ln(un + " z5>2, src 1", u & q0 & (r.z5 > 2) & (r.src == 1)); ln(un + " z5>2, one-day jump", u & q0 & (r.z5 > 2) & (r.mx > .7 * r.r5)); ln(un + " z5>2, slow climb", u & q0 & (r.z5 > 2) & (r.mx < .5 * r.r5))
