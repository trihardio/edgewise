"""Every (company, session) with a filing, for companies of $15m to $2bn: facts and returns from the first fill -> data/ev_small.parquet; and the event flags -> data/flags.parquet"""
from lib22 import *
c = duckdb.connect(); c.execute("set memory_limit='900MB'; set threads=2")
k8 = pd.read_parquet(UT / "k8.parquet", columns=["j", "k", "an", "am", "items", "ni"]); k8 = k8[(k8.k > 25) & (k8.k < T)]
c.register("p", pd.DataFrame({"cik": ciks, "j": np.arange(N)}))
forms = ["S-1", "S-3", "S-3ASR", "F-3", "424B5", "424B3", "424B4", "424B1", "424B7", "424B2", "S-8", "EFFECT", "RW", "25-NSE", "25", "15-12G", "15-12B", "10-12B", "10-12G", "8-A12B", "8-A12G", "SC 13D", "SCHEDULE 13D", "SC 13D/A", "SC 13G", "SCHEDULE 13G", "SC 13G/A", "SC TO-I", "SC TO-T", "SC 13E3", "NT 10-K", "NT 10-Q", "S-4", "DEFM14A", "DEFM14C", "PREM14A", "PRE 14C", "DEF 14C", "PRE 14A", "DEFC14A", "PREC14A", "DFAN14A", "CERTNAS", "CERTNYS", "CERT", "10-K/A", "10-Q/A", "D", "CORRESP", "UPLOAD", "SC 14F1", "FWP", "ARS", "144", "1-A", "253G2", "CT ORDER", "POS AM", "AW", "20-F", "8-K12B", "S-11", "305B2", "N-23C-2", "424B8", "PRER14C","SC 14D9"]
f = c.execute(f"select p.j, f.form, f.fd, count(*) n from '{F19}/cat.parquet' f join p using(cik) where f.form in ({','.join(repr(x) for x in forms)}) group by 1,2,3").df(); f["k"] = after_date(f.fd); f = f[(f.k > 25) & (f.k < T)]
print("forms", len(f), f.fd.min(), f.fd.max(), flush=True)
ex = [k8["items"].fillna("").str.split(",").explode()]; it = pd.DataFrame({"j": k8.j.loc[ex[0].index].values, "k": k8.k.loc[ex[0].index].values, "t": "i" + ex[0].str.strip().values}); it = it[it.t.str.match(r"^i\d\.\d\d$")]
P2 = []
for n in ["cequity", "cfoexit", "cooper", "crl", "dutch", "forbear", "guidecut", "guideup", "guideup2", "indexadd", "initdiv", "namechg", "nbo", "prefund", "record", "shortrep", "specdiv", "stratalt", "subpoena", "treasury", "trialhit", "trialmiss", "nt_restate", "nt_weak", "nt_doubt", "nt_loss", "nt_auditor", "nt_invest", "nt_acq", "nt_impair"]:
    q = pd.concat([pd.read_parquet(x) for x in sorted((UT / "fts").glob(f"{n}_20*.parquet"))]); q = q.drop_duplicates("an")
    if n.startswith("nt"): q["j"] = pd.Series(q.cik.astype(str).str.zfill(10)).map(JX).values; q = q.dropna(subset=["j"]); q["k"] = after_date(q.fd)
    else: q = q.merge(k8[["an", "j", "k"]], on="an")
    P2.append(pd.DataFrame({"j": q.j.astype(int).values, "k": q.k.astype(int).values, "t": "p_" + n}))
fl = pd.concat([it, pd.DataFrame({"j": f.j.values, "k": f.k.values, "t": "f" + f.form.values}), *P2]).drop_duplicates(); fl = fl[(fl.k > 25) & (fl.k < T)]
m = np.array([0], "f4"); mc = np.full(len(fl), np.nan, "f4"); o = np.argsort(fl.j.values); jj = fl.j.values[o]; b = np.flatnonzero(np.r_[True, jj[1:] != jj[:-1], True])
for a, z in zip(b[:-1], b[1:]): mc[o[a:z]] = np.array(MC[:, jj[a]])[fl.k.values[o[a:z]] - 1]
fl["mc0"] = mc; print("flags", len(fl), "cap missing", float(np.isnan(mc).mean()).__round__(3)); fl = fl[(fl.mc0 >= 1.5e7) & (fl.mc0 < 2e9)]; fl.drop(columns="mc0").to_parquet(W / "flags.parquet")
u = fl[["j", "k"]].drop_duplicates(); print("company-sessions", len(u), flush=True); e = features(u, hs=(5, 21, 63, 126)); e.to_parquet(W / "ev_small.parquet"); print(len(e), e.columns.tolist())
