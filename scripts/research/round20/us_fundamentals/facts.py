"""Statements as first filed -> factor panel data/fac.npz (month-ends x issuers of base.npz). Every value counts from the acceptance time of the first filing that stated it;
later restatements of the same period are ignored, except in the restatement features, which are dated by the filing that restated."""
from lib import *
import glob, time
t0 = time.time(); b = np.load(D / "base.npz"); tt = b["t"]; M = len(tt); keep = np.flatnonzero(((b["p"] >= 2) & (b["mc"] >= 3e7)).any(0)); n = len(keep); K = 228
c = duckdb.connect(); c.execute("set memory_limit='1500MB'; set threads=3; set TimeZone='America/New_York'"); c.register("cc", pd.DataFrame({"cik": ciks[keep].astype(str), "i": np.arange(n)}))
f = sorted(glob.glob(str(D / "wide/*.parquet"))); print(len(f), "files", n, "issuers")
c.execute(f"""create temp table w as select i, (year(period_end)-2008)*12+month(period_end)-1 k, quarters q, accession_number acc, form, greatest(accepted_at::date,filed_date::date) ad, * exclude(cik,accession_number,period_end,quarters,period_kind,form,fiscal_year,fiscal_period,filed_date,currency,shares_outstanding_quality,comprehensive_income,net_income_to_noncontrolling,eps_basic,shares_basic_weighted,temporary_equity,noncontrolling_interest,investing_cash_flow)
 from read_parquet({f!r}) join cc using(cik) where currency='USD' and quarters between 0 and 4 and period_end between '2008-01-01' and '2026-12-31'"""); print("rows", c.execute("select count(*), count(distinct i), min(ad), max(ad) from w").fetchone(), round(time.time() - t0), "s", flush=True)
class X:
    """value and the session index on whose evening it is known; arithmetic carries the later of the two dates"""
    def __init__(s, v, a): s.v, s.a = np.asarray(v, 'f4'), a
    def _o(s, o, fn):
        with np.errstate(all="ignore"): return X(fn(s.v, o.v), np.maximum(s.a, o.a)) if isinstance(o, X) else X(fn(s.v, o), s.a)
    def __add__(s, o): return s._o(o, np.add)
    def __sub__(s, o): return s._o(o, np.subtract)
    def __mul__(s, o): return s._o(o, np.multiply)
    def __truediv__(s, o): return s._o(o, lambda x, y: np.where(np.abs(y) > 0, x / np.where(y == 0, np.nan, y), np.nan))
    def lag(s, m):
        if not m: return s
        v = np.full_like(s.v, np.nan); a = np.zeros_like(s.a); v[:, m:] = s.v[:, :-m]; a[:, m:] = s.a[:, :-m]; return X(v, a)
    def orr(s, o): h = np.isfinite(s.v); return X(np.where(h, s.v, o.v), np.where(h, s.a, o.a))
    def z(s): return X(np.nan_to_num(s.v), s.a)                      # a missing item counts as nothing
    def pos(s): return X(np.where(s.v > 0, s.v, np.nan), s.a)
def grid(col, where, q=None):
    x = c.execute(f"select i,k,{'q,' if q else ''} arg_min({col},(ad,acc)) v, min(ad) a from w where {col} is not null and {where} group by all").df(); a = np.minimum(np.searchsorted(days, x.a.values.astype("datetime64[D]")), T + 5); out = {}
    for qq in (q or [0]):
        s = x.q.values == qq if q else slice(None); v = np.full((n, K), np.nan, 'f4'); av = np.zeros((n, K), "i2"); v[x.i.values[s], x.k.values[s]] = x.v.values[s]; av[x.i.values[s], x.k.values[s]] = a[s]; out[qq] = X(v, av)
    return out if q else out[0]
def asof(x, age=False):
    out = np.full((M, n), np.nan, "f4"); ag = np.full((M, n), np.nan, "f4"); km = (days[tt].astype("datetime64[M]").astype(int) - (2008 - 1970) * 12); r = np.arange(n)
    for m in range(M):
        for l in range(0, 9):
            k = km[m] - l
            if not 0 <= k < K: continue
            h = np.isnan(out[m]) & np.isfinite(x.v[:, k]) & (x.a[:, k] <= tt[m]); out[m, h] = x.v[h, k]; ag[m, h] = tt[m] - x.a[h, k]
    return (out, ag) if age else out
# one event for each period's first 10-Q or 10-K: (issuer, period month, session on whose evening it is known)
EV = c.execute("""with a as (select i, acc, min(ad) ad, max(k) k from w where form in ('10-K','10-Q','10-KT','10-QT') and (total_assets is not null or net_income is not null) group by all) select i,k,min(ad) a from a group by all""").df()
EA = np.minimum(np.searchsorted(days, EV.a.values.astype("datetime64[D]")), T + 5); EPE = (np.datetime64("2008-02") + EV.k.values.astype(int)).astype("datetime64[D]") - 1; EI, EK = EV.i.values, EV.k.values; ev = {}
o = {}
class Out(dict):
    """each feature becomes its month-end panel at once, so the big grids can go"""
    def __setitem__(s, k, x): o[k] = asof(x); ev[k] = np.where(x.a[EI, EK] <= EA, x.v[EI, EK], np.nan).astype('f4')
inst = lambda col: grid(col, "true")
def flow(col):
    """(trailing year, single quarter) from quarter, half-year, nine-month and year figures"""
    g = grid(col, "q between 1 and 4", [1, 2, 3, 4]); y = g[4]
    for q in (3, 2, 1): y = y.orr(g[q] + g[4].lag(3 * q) - g[q].lag(12))
    s = g[1].orr(g[4] - g[3].lag(3)).orr(g[3] - g[2].lag(3)).orr(g[2] - g[1].lag(3)); four = s + s.lag(3) + s.lag(6) + s.lag(9); return y.orr(four), s
NI, qNI = flow("net_income"); CFO, qCFO = flow("operating_cash_flow"); REV, qREV = flow("revenue"); COGS, qCOGS = flow("cost_of_revenue"); GPd, qGPd = flow("gross_profit"); OI, qOI = flow("operating_income"); EPS, qEPS = flow("eps_diluted")
GP, qGP = GPd.orr(REV - COGS), qGPd.orr(qREV - qCOGS); del GPd, qGPd, COGS, qCOGS
SGA = flow("selling_general_administrative")[0]; RD = flow("research_and_development")[0]; DA = flow("depreciation_amortization")[0]; SBC = flow("share_based_compensation")[0]; TAX, qTAX = flow("income_tax_expense"); PT = flow("pretax_income")[0]; INTX = flow("interest_expense")[0]
CAPX = flow("capital_expenditure")[0]; DIV = flow("dividends_paid")[0]; REP = flow("share_repurchase")[0]; ISS = flow("stock_issued")[0]; DI = flow("debt_issued")[0]; DR = flow("debt_repaid")[0]; print("flows", round(time.time() - t0), "s", flush=True)
A = inst("total_assets").pos(); CASH = inst("cash_and_equivalents").z() + inst("short_term_investments").z(); AR, INV, AP, CA, CL, PPE, GW, LTD, STD, EQ, LIAB, RE = (inst(k) for k in "accounts_receivable inventory accounts_payable current_assets current_liabilities ppe_net goodwill long_term_debt short_term_debt total_equity total_liabilities retained_earnings".split())
EQ = EQ.orr(inst("common_equity")); LIAB = LIAB.orr(A - EQ); DEBT = LTD.z() + STD.z(); fix = lambda x: X(np.where(np.isfinite(A.v), x.v, np.nan), np.maximum(x.a, A.a)); CASH, DEBT = fix(CASH), fix(DEBT); print("balances", round(time.time() - t0), "s", flush=True)
A4 = A.lag(12); AA = (A + A4) * .5; d4 = lambda x: x - x.lag(12); F = Out()
F["roa"] = NI / A; F["cfoa"] = CFO / A; F["gpa"] = GP / A; F["opa"] = OI / A; F["fcfa"] = (CFO - CAPX.z()) / A
F["cbop"] = (GP - SGA.z() - d4(AR).z() - d4(INV).z() + d4(AP).z()) / A; F["acc"] = (NI - CFO) / AA; F["pacc"] = X((NI - CFO).v / np.maximum(np.abs(NI.v), .01 * AA.v), np.maximum(NI.a, CFO.a)); F["noa"] = (A - CASH - LIAB + DEBT) / A4
F["ag"] = A / A4 - 1; F["eqg"] = d4(EQ) / A4; F["capxa"] = CAPX / A; F["dcapx"] = d4(CAPX / A); F["dinv"] = d4(INV).z() / AA; F["dar"] = d4(AR).z() / AA; F["dppe"] = d4(PPE) / A4; F["dgw"] = d4(GW).z() / A4; F["ddebt"] = d4(DEBT) / A4; F["dcash"] = d4(CASH) / A4
F["ndi"] = (DI.z() - DR.z()) / AA; F["lev"] = DEBT / A; F["liab"] = LIAB / A; F["casha"] = CASH / A; F["cur"] = CA / CL.pos(); F["rea"] = RE / A; F["intc"] = INTX / A; F["da"] = DA / A
GM, OM, NM, AT = GP / REV.pos(), OI / REV.pos(), NI / REV.pos(), REV / AA; F["gm"] = GM; F["om"] = OM; F["at"] = AT; F["dgm"] = d4(GM); F["dom"] = d4(OM); F["dnm"] = d4(NM); F["dat"] = d4(AT); F["droa"] = d4(NI / AA); F["dcfoa"] = d4(CFO / AA)
F["sg"] = REV / REV.lag(12).pos() - 1; qsg = qREV / qREV.lag(12).pos() - 1; F["qsg"] = qsg; F["dqsg"] = qsg - qsg.lag(3); F["qdgm"] = d4(qGP / qREV.pos()); F["qdom"] = d4(qOI / qREV.pos()); F["qdni"] = d4(qNI) / A4; F["qdcfo"] = d4(qCFO) / A4; F["qdtax"] = d4(qTAX) / A4; F["etr"] = TAX / PT.pos(); F["sbca"] = SBC / A; F["rda"] = RD.z() / A; F["rds"] = RD / REV.pos()
def sue(q, sc=None):
    """seasonal change against the spread of its own last eight seasonal changes"""
    d = d4(q); h = np.stack([d.lag(3 * i).v for i in range(1, 9)]); k = np.isfinite(h).sum(0); sd = np.where(k >= 5, np.nanstd(h, 0), np.nan); mu = np.nanmean(h, 0); return X(d.v / np.where(sd > 0, sd, np.nan), d.a), X((d.v - mu) / np.where(sd > 0, sd, np.nan), d.a)
with np.errstate(all="ignore"):
    import warnings; warnings.simplefilter("ignore")
    F["sue"], F["sued"] = sue(qNI); F["sur"], F["surd"] = sue(qREV); F["suc"], _ = sue(qCFO); F["sug"], _ = sue(qGP); F["sueps"], _ = sue(qEPS)
    h = np.stack([(qNI / A).lag(3 * i).v for i in range(8)]); k = np.isfinite(h).sum(0); F["evol"] = X(np.where(k >= 6, np.nanstd(h, 0), np.nan), qNI.a); h = np.stack([(d4(qNI)).lag(3 * i).v > 0 for i in range(4)]); F["streak"] = X(np.where(np.isfinite(d4(qNI).v), h.cumprod(0).sum(0), np.nan), d4(qNI).a)
# levels that meet the market value later
for k, x in dict(rNI=NI, rCFO=CFO, rREV=REV, rGP=GP, rOI=OI, rFCF=CFO - CAPX.z(), rEQ=EQ, rDEBT=DEBT, rCASH=CASH, rREP=REP.z() + X(NI.v * 0, NI.a), rDIV=DIV.z() + X(NI.v * 0, NI.a), rISS=ISS.z() + X(NI.v * 0, NI.a), rRD=RD, rSBC=SBC, rA=A, rqdNI=d4(qNI), rNCA=CA - LIAB).items(): F[k] = x
x = EV; ai = EA; pe = EPE; v = np.full((n, K), np.nan); av = np.zeros((n, K), "i2"); v[x.i, x.k] = (x.a.values.astype("datetime64[D]") - pe).astype(int); av[x.i, x.k] = ai; L = X(v, av); F["late"] = L; F["dlate"] = d4(L)
_, o["fage"] = asof(qNI, True)          # fage: sessions since the newest quarter was filed
# restatements: a later filing gives another figure for a period already filed
for nm, col in (("rsNI", "net_income"), ("rsEQ", "total_equity")):
    x = c.execute(f"""with a as (select i,k,q,acc,ad,{col} v, first_value({col}) over (partition by i,k,q order by ad,acc) f from w where {col} is not null and {'q=4' if nm == 'rsNI' else 'true'}) select i, ad a, sum(v-f) d from a where abs(v-f)>0.01*abs(f) group by all""").df(); ai = np.searchsorted(days, x.a.values.astype("datetime64[D]")); G = np.zeros((T + 1, n), "f4"); np.add.at(G, (np.minimum(ai, T), x.i.values), x.d.values); C = np.cumsum(G, 0, dtype="f8"); o[nm] = (C[tt] - C[np.maximum(tt - 252, 0)]).astype("f4") / o["rA"]
res = {}
for k, v in o.items(): res[k] = np.where(np.isfinite(v), v, np.nan).astype("f4")
np.savez(D / "fac.npz", keep=keep, **res); np.savez(D / "ev.npz", j=keep[EI], k=EK, a=EA, **ev); u = ((b["p"] >= 3) & (b["mc"] >= 1e8) & (b["mc"] < 1e10))[:, keep]; print("saved", len(res), round(time.time() - t0), "s")
for m in range(20, M, 24): print(days[tt[m]], int(u[m].sum()), {k: int(100 * np.isfinite(res[k][m][u[m]]).mean()) for k in ("roa", "gpa", "acc", "ag", "sue", "sur", "dgm", "late", "rREP")})
