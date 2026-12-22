"""Survivor-free US daily panel, 2010 on, one column per SEC issuer (CIK) that ever filed a Form 4.
Issuer -> CUSIP through the ticker on its own Form 4s; the CUSIP chain is followed through ticker changes, reverse splits and the move to OTC.
Prices: SEC fails-to-deliver closes (dead and living names). Where a Yahoo series moves with them day by day it is used instead (open, volume, dividends).
-> data/panel.npz: days, ciks, R (daily total return, 0 when no print), P (raw price as printed), O (open/close-1 factor), DV (dollar volume, nan if no Yahoo), LAST (last index with a print), SRC (1 Yahoo)"""
import duckdb, numpy as np, pandas as pd, re
from pathlib import Path
D = Path(__file__).parent / "data"; c = duckdb.connect(); c.execute("set memory_limit='1500MB'; set threads=2; set preserve_insertion_order=false")
c.execute(f"create table cal as select d, (row_number() over(order by d)-1)::int i from (select distinct d from '{D}/yh.parquet' where sym='SPY' and d>='2009-12-01')")
days = c.execute("select d from cal order by i").df().d.values.astype("datetime64[D]"); T = len(days)
c.execute(f"create view f as select cusip, regexp_replace(sym,'[^A-Z]','','g') sym, p, de, cal.i-1 i, s from '{D}/ftd.parquet' f join cal on f.s=cal.d")
c.execute(f"create table tk as select cik, regexp_replace(tk,'[^A-Z]','','g') tk, min(a) a, max(b) b, sum(n) n from '{D}/tk.parquet' where b>='2009-06-01' group by 1,2")
# a CUSIP belongs to the issuer whose Form 4s used that ticker while the CUSIP traded under it
m = c.execute("""with x as (select cusip,sym,min(s) s0,max(s) s1,count(*) k from f group by 1,2)
 select cusip,cik,tk,s0,s1,k,n, greatest(0, date_diff('day',greatest(s0,a-120),least(s1,b+120))) ov from x join tk on x.sym=tk.tk where greatest(s0,a-120)<=least(s1,b+120)""").df()
m = m.sort_values(["ov", "n"], ascending=False).drop_duplicates("cusip")
span = c.execute("select cusip,min(i) i0,max(i) i1,count(*) k,any_value(de) de from f group by 1").df().set_index("cusip")
bad = re.compile(r"\b(WTS?|WARRANTS?|UNITS?|RIGHTS?|RTS|PFD|PREF|PREFERRED|NOTES?|DEB|ETF|ETN)\b")
ass = dict(zip(m.cusip, m.cik)); six = {}
for cu, ci in ass.items(): six.setdefault(cu[:6], ci)
for cu in span.index:
    if cu not in ass and cu[:6] in six and str(cu[6:8]).isdigit(): ass[cu] = six[cu[:6]]
g = {}
for cu, ci in ass.items():
    if not bad.search(str(span.de.get(cu, ""))): g.setdefault(ci, []).append(cu)
chain = []
for ci, cs in g.items():
    direct = set(m.cusip[m.cik == ci]) if len(cs) > 1 else set(cs)
    base = max(cs, key=lambda x: (x in direct, span.k[x])); lo, hi = span.i0[base], span.i1[base]; use = [(base, 0, T)]
    while True:   # successors and predecessors of the main CUSIP
        nx = [x for x in cs if x not in [u[0] for u in use] and span.i0[x] >= hi - 12 and span.i0[x] <= hi + 260]
        if not nx: break
        x = min(nx, key=lambda x: span.i0[x]); use.append((x, hi + 1, T)); hi = max(hi, span.i1[x])
    while True:
        nx = [x for x in cs if x not in [u[0] for u in use] and span.i1[x] <= lo + 12 and span.i1[x] >= lo - 260]
        if not nx: break
        x = max(nx, key=lambda x: span.i1[x]); use.append((x, 0, lo - 1)); lo = min(lo, span.i0[x])
    chain += [(ci, *u) for u in use]
chain = pd.DataFrame(chain, columns=["cik", "cusip", "a", "b"]); c.register("ch", chain)
print("issuers with a price chain", chain.cik.nunique(), "cusips", len(chain), flush=True)
F = c.execute("select ch.cik, f.i, median(f.p)::float p, any_value(f.cusip) cu from f join ch on f.cusip=ch.cusip and f.i between ch.a and ch.b where f.i>=0 group by 1,2 order by 1,2").df()
print("prints", len(F), flush=True)
cand = c.execute(f"select distinct tk.cik, y.sym from tk join (select distinct sym, regexp_replace(sym,'[^A-Z]','','g') s from '{D}/yh.parquet') y on y.s=tk.tk").df().groupby("cik").sym.apply(list).to_dict()
c.execute(f"create table yp as select sym,cal.i i,o,h,l,c,v from '{D}/yh.parquet' y join cal using(d) order by sym,i")
sp = c.execute(f"select symbol sym, report_date::date d, split_factor sf from '{D}/defeatbeta/data/US/stock_split_events.parquet' where report_date>='2009-12-01'").df()
dv = c.execute(f"select symbol sym, report_date::date d, amount::double a from '{D}/defeatbeta/data/US/stock_dividend_events.parquet' where report_date>='2009-12-01'").df()
def sf(x):
    a, b = (re.split(r"[:/]", str(x)) + ["1"])[:2]; return float(a) / float(b)
sp["f"] = sp.sf.map(sf); sp["i"] = np.searchsorted(days, sp.d.values.astype("datetime64[D]")); dv["i"] = np.searchsorted(days, dv.d.values.astype("datetime64[D]"))
SP = {k: list(zip(x.i, x.f)) for k, x in sp.groupby("sym")}; DVD = {k: list(zip(x.i, x.a)) for k, x in dv.groupby("sym")}
ciks = np.array(sorted(chain.cik.unique())); N = len(ciks); col = {k: j for j, k in enumerate(ciks)}
R = np.zeros((T, N), "f4"); P = np.full((T, N), np.nan, "f4"); O = np.full((T, N), np.nan, "f4"); DV = np.full((T, N), np.nan, "f4"); LAST = np.full(N, -1); SRC = np.zeros(N, "i1"); YS = np.array([""] * N, dtype=object); stats = dict(split_guess=0, rev=0, spike=0, yfix=0)
fwd = np.array([1/2, 1/3, 2/3, 1/4, 1/5, 1/10, 4/5, 1/20])
def ftd_ret(ix, p, cu):
    """returns between prints, splits guessed: a new CUSIP with a jump is a reverse split; a same-CUSIP drop onto a split fraction from above $15 is a forward split"""
    keep = np.ones(len(p), bool)
    for k in range(1, len(p) - 1):   # single bad prints: out and back
        a, b, d = p[k] / p[k - 1], p[k + 1] / p[k], p[k + 1] / p[k - 1]
        if (a > 2.5 or a < .4) and .7 < d < 1.4 and (b < .55 or b > 1.8): keep[k] = False
    stats["spike"] += int((~keep).sum()); ix, p, cu = ix[keep], p[keep], cu[keep]
    r = p[1:] / p[:-1]; ch = cu[1:] != cu[:-1]
    rev = ch & (r > 1.7); stats["rev"] += int(rev.sum()); r = np.where(rev, r / np.round(r), r)
    q = np.abs(r[:, None] / fwd - 1).min(1) < .025; k = fwd[np.abs(r[:, None] / fwd - 1).argmin(1)]; s = q & (p[:-1] > 15) & (r < .85) & ((r < .7) | ch); stats["split_guess"] += int(s.sum()); r = np.where(s, r / k, r)
    return ix, p, np.r_[1, r] - 1
def clean(y):
    """Yahoo rows: of two rows for one day keep the one nearer the neighbours; drop single prints that jump out and come straight back"""
    lc = np.log(y["c"].astype("f8")); i = y["i"]; k = np.ones(len(i), bool)
    for d in np.flatnonzero(i[1:] == i[:-1]):
        ref = lc[d + 2] if d + 2 < len(i) else lc[d - 1]; k[d if abs(lc[d] - ref) > abs(lc[d + 1] - ref) else d + 1] = False
    y = {a: b[k] for a, b in y.items()}; lc = np.log(y["c"].astype("f8")); a, b = np.diff(lc)[:-1], np.diff(lc)[1:]
    k = np.r_[True, ~((np.abs(a) > .9) & (np.abs(a + b) < .35)), True]; stats["spike"] += int((~k).sum()); return {a: b[k] for a, b in y.items()}
for ci, x in F.groupby("cik", sort=False):
    j = col[ci]; ix, p, cu = x.i.values, x.p.values.astype("f8"), x.cu.values
    ix, p, r = ftd_ret(ix, p, cu); best = None
    for s in cand.get(ci, []):
        y = c.execute("select i,o,c,v from yp where sym=? order by i", [s]).fetchnumpy()
        if len(y["i"]) < 20: continue
        y = clean(y)
        com, ia, ib = np.intersect1d(ix, y["i"], return_indices=True)
        if len(com) < 20: continue
        e = np.abs(np.diff(np.log(y["c"][ib].astype("f8"))) - np.diff(np.cumsum(np.log1p(np.clip(r, -.999, None)))[ia])) < .02
        if e.mean() > .85 and (best is None or len(com) > best[0]): best = (len(com), s, y)
    P[ix, j] = p; R[ix, j] = r; LAST[j] = ix[-1]
    if best:
        _, s, y = best; yi, yc, yo = y["i"], y["c"].astype("f8"), y["o"].astype("f8"); yr = np.r_[0, yc[1:] / yc[:-1] - 1]
        for i, a in DVD.get(s, []):
            k = np.searchsorted(yi, i)
            if 0 < k < len(yi) and yi[k] == i and a < .5 * yc[k - 1]: yr[k] += a / yc[k - 1]
        big = np.flatnonzero(np.abs(yr) > .6)
        for k in big:   # a wild Yahoo day that the SEC prints deny
            q = np.flatnonzero(ix == yi[k])
            if len(q) and q[0] and ix[q[0] - 1] == yi[k] - 1 and abs(r[q[0]]) < .2: yr[k] = r[q[0]]; stats["yfix"] += 1
        fac = np.ones(len(yi))
        for i, a in SP.get(s, []):
            if a > 0: fac[yi < i] *= a
        after = ix > yi[-1]; R[:yi[-1] + 1, j] = 0; R[yi, j] = yr; P[yi, j] = yc * fac; O[yi, j] = yo / yc; DV[yi, j] = yc * y["v"]
        LAST[j] = max(yi[-1], ix[-1]) if after.any() else yi[-1]; SRC[j] = 1; YS[j] = s
# how a series ended: a deal leaves Form 4 dispositions to the issuer (code D) around the last print, or a pinned price; anything else is an unexplained end
dd = c.execute(f"select issuer_cik cik, event_date d from read_parquet('{D}/ZipLime/data/pit/knowledge_year=*/*.parquet', union_by_name=true) where transaction_code='D' and event_date>='2009-12-01' group by 1,2").df()
dd["i"] = np.searchsorted(days, dd.d.values.astype("datetime64[D]")); DD = dd.groupby("cik").i.apply(np.array).to_dict(); END = np.zeros(N, "i1")   # 0 alive, 1 deal, 2 unexplained
for j, k in enumerate(ciks):
    if LAST[j] >= T - 25: continue
    q = DD.get(k, np.array([])); x = P[max(0, LAST[j] - 25):LAST[j] + 1, j]; x = x[np.isfinite(x)]
    END[j] = 1 if ((q >= LAST[j] - 10) & (q <= LAST[j] + 45)).any() or (len(x) > 5 and x[-1] > 1 and np.std(np.diff(np.log(x))) < .006) else 2
print("ends: alive, deal, unexplained", np.bincount(END), "unexplained from above $1:", int(((END == 2) & (np.array([P[LAST[j], j] for j in range(N)]) > 1)).sum()))
np.savez(D / "panel.npz", END=END, days=days, ciks=ciks, R=R, P=P, O=O, DV=DV, LAST=LAST, SRC=SRC, YS=YS.astype(str)); print(stats, "T,N", T, N, "yahoo", SRC.sum())
for y in range(2010, 2027):
    a = np.flatnonzero(days.astype("datetime64[Y]").astype(int) + 1970 == y); al = np.isfinite(P[a]).sum(0) > 20; print(y, "alive", al.sum(), "of them Yahoo", int((al & (SRC == 1)).sum()), "ending this year", int((al & (LAST <= a[-1]) & (LAST >= a[0]) & (LAST < T - 25)).sum()))
