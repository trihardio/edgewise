"""Facts for every company in data/ndx.npz on every evening, using only what was public that evening. -> data/feat.npz (days x companies, raw values, float32)
Price facts from total returns; earnings day from 8-K item 2.02 (first session that opens after the notice); accounts as first filed (round 20 us_fundamentals, month-end values carried forward); insiders from Form 4 by acceptance time."""
import duckdb, numpy as np, pandas as pd, warnings
from walk import D
warnings.filterwarnings("ignore"); R2 = D.parents[2]; z = np.load(D / "ndx.npz"); days, M, J, R = z["days"], z["M"], z["j"], z["R"].astype("f8"); T, K = R.shape; q = z["qqq"]
F = {}; X = np.cumsum(np.log1p(np.clip(R, -.95, 5)), 0); QX = np.cumsum(np.log1p(q)); first = np.array([np.flatnonzero(np.isfinite(z["P"][:, k]))[0] for k in range(K)]); live = np.arange(T)[:, None] >= first; X[~live] = np.nan
lag = lambda a, n: np.r_[np.full((n,) + a.shape[1:], np.nan), a[:-n]]; ro = lambda a, n, f, m=None: getattr(pd.DataFrame(a).rolling(n, min_periods=m or int(.8 * n)), f)().values
mom = lambda n, s=0: (lag(X, s) if s else X) - lag(X, n)
for k, v in dict(r5=mom(5), r21=mom(21), r63=mom(63), r126=mom(126), r126_21=mom(126, 21), r252=mom(252), r252_21=mom(252, 21), r189_21=mom(189, 21), r504_252=mom(504, 252)).items(): F[k] = v
Rn = np.where(live, R, np.nan); F["vol21"], F["vol63"], F["vol252"] = (ro(Rn, n, "std") for n in (21, 63, 252)); F["max21"] = ro(Rn, 21, "max")
F["hi252"] = X - ro(X, 252, "max", 126); F["hi63"] = X - ro(X, 63, "max"); F["lo252"] = X - ro(X, 252, "min", 126); F["ma50"] = X - ro(X, 50, "mean"); F["ma200"] = X - ro(X, 200, "mean", 150); F["ma50_200"] = F["ma200"] - F["ma50"]
F["sr126"] = F["r126_21"] / (F["vol252"] * 126 ** .5); F["sr252"] = F["r252_21"] / (F["vol252"] * 252 ** .5); up = ro((Rn > 0).astype("f8"), 252, "mean", 126); F["smooth"] = np.sign(F["r252_21"]) * (2 * up - 1)          # many small rises beat one jump
qm = np.broadcast_to(q[:, None], R.shape); mq = ro(qm, 126, "mean"); mr = ro(Rn, 126, "mean"); cov = ro(Rn * qm, 126, "mean") - mr * mq; vq = ro(qm, 126, "var"); beta = cov / vq; F["beta"] = beta; res = Rn - lag(beta, 1) * qm; rs = ro(res, 252, "std", 126); F["rm252"] = lag(ro(res, 231, "mean", 126), 21) / rs; F["rm126"] = lag(ro(res, 105, "mean", 80), 21) / rs; F["ivol63"] = ro(res, 63, "std"); F["rr21"] = ro(res, 21, "mean") / rs
DV = pd.DataFrame(z["DV"]).ffill(limit=5).values; F["dv"] = np.log(ro(DV, 63, "mean", 20)); F["dvshock"] = np.log(ro(DV, 21, "mean", 10)) - np.log(ro(DV, 252, "mean", 60)); F["amom"] = F["r21"] * np.nan_to_num(F["dvshock"])
ten = np.full((T, K), np.nan)
for k in range(K):
    c = 0
    for t in range(T):
        c = c + 1 if M[t, k] else 0; ten[t, k] = c
ten[:, M[0]] += 2000 * (np.cumprod(M[:, M[0]], 0)); F["tenure"] = np.minimum(ten, 1500); F["lage"] = np.log(np.maximum(np.arange(T)[:, None] - first, 1)); F["lage"][:, first < 30] = np.log(3000)
# earnings: move of the two sessions around the notice over QQQ, and what followed
c = duckdb.connect(); k8 = c.execute(f"select j,k,items from '{R2}/round20/us_text/data/k8.parquet' where k>0 and not am and items like '%2.02%' order by j,k").df(); XQ = X - QX[:, None]
ear, age = np.full((T, K), np.nan), np.full((T, K), np.nan); ear2 = ear.copy(); n8 = np.zeros(K, int)
for n in range(K):
    ks = np.unique(k8.k.values[k8.j.values == J[n]]) if J[n] >= 0 else []; ks = [k for k in ks if 2 < k < T]; n8[n] = len(ks); prev = np.nan
    for a, k in enumerate(ks):
        e = min(T, ks[a + 1] if a + 1 < len(ks) else T, k + 130); v = XQ[k, n] - XQ[k - 1, n]; ear[k:e, n] = v; ear2[k:e, n] = np.nanmean([v, prev]); prev = v; age[k:e, n] = np.arange(e - k)
yr = days.astype("datetime64[Y]").astype(int) + 1970; print("member days with an earnings day behind them", {int(y): round(float((M & np.isfinite(ear))[yr == y].sum() / M[yr == y].sum()), 2) for y in range(2010, 2027)})
F["ear"], F["ear2"], F["eage"] = ear, ear2, age; sd = F["vol63"]; F["ears"] = ear / (lag(sd, 5))
# accounts as first filed, month-end values
b = np.load(R2 / "round20/us_fundamentals/data/base.npz"); f = np.load(R2 / "round20/us_fundamentals/data/fac.npz"); keep = f["keep"]; pos = {j: i for i, j in enumerate(keep)}; ci = np.array([pos.get(j, -1) for j in J]); tt = b["t"]; mi = np.searchsorted(tt, np.arange(T), side="right") - 1
def month(a, c): v = np.where(c >= 0, a[:, np.maximum(c, 0)], np.nan); v = np.where(mi[:, None] >= 0, v[np.maximum(mi, 0)], np.nan); return v
mc = month(b["mc"], J); P0 = b["p"]; F["lmc"] = np.log(mc) + (X - np.where(mi[:, None] >= 0, X[tt[np.maximum(mi, 0)]], np.nan)); mcd = np.exp(F["lmc"])          # moves with the price since the month-end
for k in ("iss12", "iss3", "r36"): F[k] = month(b[k], J)
for k in "roa cfoa gpa opa fcfa cbop acc noa ag dcapx gm om dgm dom droa sg qsg dqsg qdgm qdom qdni sbca rda rds sue sued sur surd sug sueps evol streak lev casha etr late".split(): F["f_" + k] = month(f[k], ci)
for nm, k in dict(ep="rNI", cfp="rCFO", sp="rREV", fcfp="rFCF", gpp="rGP", bp="rEQ", repp="rREP", sbcp="rSBC").items(): F["v_" + nm] = month(f[k], ci) / mcd
F["f_r40"] = F["f_qsg"] + month(f["rFCF"], ci) / month(f["rREV"], ci)                                   # growth plus free cash margin
# insiders: open-market buys and sells of officers and directors over the last 126 sessions
ck = np.load(R2 / "round19/us_factory/data/meta.npz")["ciks"].astype(str); w = pd.DataFrame({"issuer_cik": [ck[j] for j in J if j >= 0], "n": [i for i, j in enumerate(J) if j >= 0]}); c.register("w", w); c.execute("set memory_limit='1000MB'; set threads=2; set TimeZone='America/New_York'")
i = c.execute(f"""select n, knowledge_date::timestamp k, transaction_code tc, coalesce(is_10b5_1,false) pl, coalesce(transaction_value,shares*price) v, reporting_owner_names who from '{R2}/round19/us_factory/data/ZipLime/data/pit/insider_trading.delta/*.parquet' join w using(issuer_cik)
 where transaction_code in ('P','S') and not coalesce(is_derivative,false) and (is_officer or is_director) and knowledge_date>='2009-06-01'""").df(); i = i.drop_duplicates(); i["d"] = np.searchsorted(days, (i.k + pd.Timedelta(hours=8)).values.astype("datetime64[D]")); i = i[i.d < T]          # public after 16:00 counts from the next session's evening
print("insider rows", len(i), i.groupby(i.k.dt.year).size().to_dict()); B, S, NB, NS = (np.zeros((T, K)) for _ in range(4)); ok = i.v.between(1e4, 1e10); i = i[ok]
for A, s in ((B, i[i.tc == "P"]), (S, i[(i.tc == "S")])): np.add.at(A, (s.d.values, s.n.values), s.v.values)
g = i.drop_duplicates(["d", "n", "who", "tc"]); np.add.at(NB, (g[g.tc == "P"].d.values, g[g.tc == "P"].n.values), 1); np.add.at(NS, (g[(g.tc == "S")].d.values, g[(g.tc == "S")].n.values), 1); s6 = lambda a, n=126: ro(a, n, "sum", 1)
no = J < 0; F["i_buy"] = s6(NB); F["i_sell"] = s6(NS); F["i_net"] = (F["i_buy"] - F["i_sell"]) / (F["i_buy"] + F["i_sell"] + 3); F["i_sellv"] = s6(S) / mcd; F["i_buyv"] = np.log1p(s6(B, 63))
for k in ("i_buy", "i_sell", "i_net", "i_sellv", "i_buyv"): F[k] = np.where(no, np.nan, F[k])
np.savez(D / "feat.npz", names=np.array(list(F)), **{k: np.where(np.isfinite(v), v, np.nan).astype("f4") for k, v in F.items()}); cv = {k: round(float(np.isfinite(v[yr >= 2011])[M[yr >= 2011]].mean()), 2) for k, v in F.items()}; print(len(F), "facts; share present under .9:", {k: v for k, v in cv.items() if v < .9})
