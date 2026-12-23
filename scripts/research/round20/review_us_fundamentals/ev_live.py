"""Own event table: every first 10-Q/10-K of a period, own account facts from first-filed values known at acceptance. -> data/evL_a.npz. No lab code used."""
import duckdb, numpy as np, pandas as pd
W = "../us_fundamentals/data_live/wide"; R19 = "../../round19/us_factory/data"
c = duckdb.connect(); c.execute("set memory_limit='1200MB'; set threads=2; set preserve_insertion_order=false; set timezone='America/New_York'")
FL = "revenue cost_of_revenue gross_profit research_and_development selling_general_administrative operating_income interest_expense pretax_income income_tax_expense net_income depreciation_amortization share_based_compensation operating_cash_flow capital_expenditure dividends_paid share_repurchase stock_issued debt_issued".split()
BL = "cash_and_equivalents short_term_investments accounts_receivable inventory current_assets ppe_net goodwill intangible_assets total_assets accounts_payable current_liabilities short_term_debt long_term_debt total_liabilities common_equity total_equity retained_earnings".split()
SH = "shares_basic_weighted shares_diluted_weighted".split()
src = f"read_parquet('{W}/*.parquet', union_by_name=true)"
mm = "(year(period_end - interval 10 day)*12 + month(period_end - interval 10 day) - 1 - 24000)"
c.execute(f"create table f as select *, cik::bigint ck, {mm}::int m, epoch(accepted_at)::bigint ta from {src} where coalesce(currency,'USD')='USD' and period_end<=filed_date and quarters between 0 and 4")
def first(cols, where, g):
    s = ",".join(f"arg_min({x},ta) filter({x} is not null)::double {x}, coalesce(min(ta) filter({x} is not null),0)::bigint t_{x}" for x in cols)
    return c.execute(f"select {g}, {s} from f where {where} group by {g} order by {g}").df()
def keyed(d, cols, k):
    return k, {x: d[x].values.astype("f8") for x in cols}, {x: d["t_" + x].values.astype("i8") for x in cols}
d = first(FL + SH, "quarters between 1 and 4", "ck,m,quarters"); kf, F, TF = keyed(d, FL + SH, d.ck.values * 10000 * 5 + d.m.values * 5 + d.quarters.values); o = np.argsort(kf); kf = kf[o]; F = {k: v[o] for k, v in F.items()}; TF = {k: v[o] for k, v in TF.items()}; print("flow keys", len(kf), flush=True)
d = first(BL, "true", "ck,m"); kb, B, TB = keyed(d, BL, d.ck.values * 10000 + d.m.values); print("balance keys", len(kb), flush=True)
e = c.execute("""with a as (select accession_number acc, any_value(ck) ck, any_value(form) form, min(ta) ta, any_value(filed_date) fd, coalesce(max(period_end) filter(quarters>0), max(period_end)) pe,
  coalesce(max(m) filter(quarters>0), max(m)) m, max(shares_outstanding) filter(shares_outstanding_quality='ok') so from f where form in ('10-Q','10-K') group by 1)
  select * from a qualify row_number() over(partition by ck,m order by ta,acc)=1 order by ck,ta""").df()
e = e[e.m == e.groupby("ck").m.cummax()].reset_index(drop=True); print("events", len(e), flush=True)
t = e.ta.values; ck = e.ck.values; m = e.m.values
def look(keys, V, T, q):
    i = np.minimum(np.searchsorted(keys, q), len(keys) - 1); ok = keys[i] == q; v = np.where(ok, V[i], np.nan); return np.where(ok & (T[i] <= t), v, np.nan)
def fl(x, lag, q): return look(kf, F[x], TF[x], ck * 50000 + (m - lag) * 5 + q)
def ba(x, lag): return look(kb, B[x], TB[x], ck * 10000 + (m - lag))
def single(x, lag):
    r = fl(x, lag, 1)
    for q in (2, 3, 4): r = np.where(np.isfinite(r), r, fl(x, lag, q) - fl(x, lag + 3, q - 1))
    return r
Q = {x: np.array([single(x, 3 * j) for j in range(13)]) for x in FL}   # quarter value j quarters back
def ttm(x, j=0):
    s = Q[x][j:j + 4].sum(0); return np.where(np.isfinite(s), s, fl(x, 3 * j, 4))
z0 = lambda v: np.nan_to_num(v)
A = {j: {x: ba(x, 3 * j) for x in BL} for j in (0, 1, 4, 8)}
ta0, ta4 = A[0]["total_assets"], A[4]["total_assets"]; ta0 = np.where(ta0 > 1e5, ta0, np.nan); ta4 = np.where(ta4 > 1e5, ta4, np.nan); av = np.where(np.isfinite(ta4), (ta0 + ta4) / 2, ta0)
S, NI, CF, GP = Q["revenue"], Q["net_income"], Q["operating_cash_flow"], np.where(np.isfinite(Q["gross_profit"]), Q["gross_profit"], Q["revenue"] - Q["cost_of_revenue"]); OI = Q["operating_income"]
St = lambda j=0: ttm("revenue", j); pos = lambda v: np.where(v > 1e4, v, np.nan)
def sue(X):   # year-on-year change over the spread of the eight changes before it
    d = X[:9] - X[4:13]; n = np.isfinite(d[1:]).sum(0); s = np.nanstd(np.where(n >= 5, d[1:], np.nan), 0); return d[0] / np.where(s > 0, s, np.nan)
import warnings; warnings.simplefilter("ignore")
eq = np.where(np.isfinite(A[0]["common_equity"]), A[0]["common_equity"], A[0]["total_equity"]); debt = z0(A[0]["short_term_debt"]) + z0(A[0]["long_term_debt"]); debt4 = z0(A[4]["short_term_debt"]) + z0(A[4]["long_term_debt"]); cash = z0(A[0]["cash_and_equivalents"]) + z0(A[0]["short_term_investments"])
shb = np.where(np.isfinite(fl("shares_basic_weighted", 0, 1)), fl("shares_basic_weighted", 0, 1), fl("shares_basic_weighted", 0, 4)); shp = fl("shares_basic_weighted", 12, 1); shp = np.where(np.isfinite(shp), shp, fl("shares_basic_weighted", 12, 4)); shq = fl("shares_basic_weighted", 3, 1)
g = lambda a, b: a / pos(b) - 1
X = dict(
 a_sg=g(S[0], S[4]), a_sg1=g(S[1], S[5]), a_dsg=g(S[0], S[4]) - g(S[1], S[5]), a_sgq=g(S[0], S[1]), a_sgt=g(St(), St(4)), a_sg2=g(St(), St(8)), a_sues=sue(S), a_suee=sue(NI), a_sueg=sue(GP), a_suec=sue(CF),
 a_dsa=(S[0] - S[4]) / ta0, a_dea=(NI[0] - NI[4]) / ta0, a_dga=(GP[0] - GP[4]) / ta0, a_doa=(OI[0] - OI[4]) / ta0, a_dca=(CF[0] - CF[4]) / ta0, a_dea1=(NI[1] - NI[5]) / ta0,
 a_gm=GP[0] / pos(S[0]), a_dgm=GP[0] / pos(S[0]) - GP[4] / pos(S[4]), a_dgmq=GP[0] / pos(S[0]) - GP[1] / pos(S[1]), a_om=OI[0] / pos(S[0]), a_dom=OI[0] / pos(S[0]) - OI[4] / pos(S[4]), a_domq=OI[0] / pos(S[0]) - OI[1] / pos(S[1]),
 a_nm=NI[0] / pos(S[0]), a_dnm=NI[0] / pos(S[0]) - NI[4] / pos(S[4]), a_roa=ttm("net_income") / av, a_roaq=NI[0] / av, a_droa=ttm("net_income") / av - ttm("net_income", 4) / ta4, a_gpa=GP[:4].sum(0) / av, a_opa=ttm("operating_income") / av, a_cfa=ttm("operating_cash_flow") / av, a_cfq=CF[0] / av,
 a_acc=(ttm("net_income") - ttm("operating_cash_flow")) / av, a_accq=(NI[0] - CF[0]) / av, a_rda=z0(ttm("research_and_development")) / av, a_rds=z0(Q["research_and_development"][0]) / pos(S[0]), a_drd=(Q["research_and_development"][0] - Q["research_and_development"][4]) / ta0, a_sga=Q["selling_general_administrative"][0] / pos(S[0]), a_dsga=Q["selling_general_administrative"][0] / pos(S[0]) - Q["selling_general_administrative"][4] / pos(S[4]),
 a_sbc=ttm("share_based_compensation") / av, a_ag=ta0 / ta4 - 1, a_agq=ta0 / A[1]["total_assets"] - 1, a_shg=shb / pos(shp) - 1, a_shq=shb / pos(shq) - 1, a_ddebt=(debt - debt4) / ta0, a_capex=np.abs(ttm("capital_expenditure")) / av, a_dinv=(z0(A[0]["inventory"]) - z0(A[4]["inventory"])) / ta0, a_dar=(A[0]["accounts_receivable"] - A[4]["accounts_receivable"]) / ta0,
 a_dso=A[0]["accounts_receivable"] / pos(S[0]) - A[4]["accounts_receivable"] / pos(S[4]), a_cash=cash / ta0, a_cur=A[0]["current_assets"] / pos(A[0]["current_liabilities"]), a_lev=debt / ta0, a_eqa=eq / ta0, a_tl=A[0]["total_liabilities"] / ta0, a_size=np.log(ta0), a_run=cash / np.where(ttm("operating_cash_flow") < 0, -ttm("operating_cash_flow"), np.nan),
 a_re=A[0]["retained_earnings"] / ta0, a_gw=(z0(A[0]["goodwill"]) + z0(A[0]["intangible_assets"])) / ta0, a_iss=z0(ttm("stock_issued")) / av, a_rep=z0(np.abs(ttm("share_repurchase"))) / av, a_div=z0(np.abs(ttm("dividends_paid"))) / av, a_tax=ttm("income_tax_expense") / np.where(ttm("pretax_income") > 0, ttm("pretax_income"), np.nan), a_turn=St() / av, a_at4=(A[0]["accounts_payable"] - A[4]["accounts_payable"]) / ta0,
 a_dcash=(cash - z0(A[4]["cash_and_equivalents"]) - z0(A[4]["short_term_investments"])) / ta0, a_ppe=A[0]["ppe_net"] / ta0, a_dlt=(z0(A[0]["long_term_debt"]) - z0(A[1]["long_term_debt"])) / ta0, a_int=ttm("interest_expense") / pos(debt), a_lag=(e.ta.values / 86400 - (pd.to_datetime(e.pe).values.astype("datetime64[s]").astype("i8") / 86400)).astype("f8"), a_k=(e.form == "10-K").values.astype("f8"), a_n=e.groupby("ck").cumcount().values.astype("f8"))
X["a_dlag"] = X["a_lag"] - pd.Series(X["a_lag"]).groupby(ck).shift(4).values
RAW = dict(ni=ttm("net_income"), s=St(), gp=GP[:4].sum(0), cf=ttm("operating_cash_flow"), cx=np.abs(z0(ttm("capital_expenditure"))), eq=eq, cash=cash, debt=debt, tl=A[0]["total_liabilities"], ca=A[0]["current_assets"], rd=z0(ttm("research_and_development")), dni=NI[0] - NI[4], ds=S[0] - S[4], dgp=GP[0] - GP[4], dcf=CF[0] - CF[4], ta=ta0, iss=z0(ttm("stock_issued")), rep=z0(np.abs(ttm("share_repurchase"))), oi=ttm("operating_income"), niq=NI[0], shb=shb, so=e.so.values)
names = list(X); M = np.array([np.where(np.isfinite(X[k]), X[k], np.nan) for k in names], "f4").T
np.savez("data/evL_a.npz", ck=ck, m=m, ta=t, pe=pd.to_datetime(e.pe).values.astype("datetime64[D]"), form=(e.form == "10-K").values, acc=e.acc.values.astype(str), names=names, X=M, **{"r_" + k: np.asarray(v, "f8") for k, v in RAW.items()})
print(len(names), "facts; filled share", {k: round(float(np.isfinite(M[:, i]).mean()), 2) for i, k in enumerate(names)}); print(pd.Series(pd.to_datetime(e.ta, unit="s").dt.year).value_counts().sort_index().to_dict())
i = np.flatnonzero((ck == 320193))[-3:]; print("Apple check: ttm sales, ttm profit, quarter growth", [(str(e.pe[k])[:10], RAW["s"][k] / 1e9, RAW["ni"][k] / 1e9, round(X["a_sg"][k], 4)) for k in i])
