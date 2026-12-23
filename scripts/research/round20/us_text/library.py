"""Every filing event type of $300m+ stocks as one library: 8-K items, item pairs, amendments, filing hour; other forms; phrases. One row per (company, session) with returns from the next open and against matched stocks.
-> data/lib_e.parquet (unique company-sessions), data/lib_t.parquet (o = row of lib_e, ty = event type, since = sessions since the company's last event of that type)."""
from pipe1 import *
from itertools import combinations
import glob
def main():
    ok = np.zeros((T, N), bool)
    for t in range(400, T): m = np.array(MC[t - 1]); p = np.array(P[t - 1]); p = np.where(np.isfinite(p), p, np.array(P[t - 2])); d = np.array(DV20[t - 1]); ok[t] = (m >= 3e8) & (p >= 3) & ~(d < 2e6) & (LAST >= t)
    print("grid", ok.sum(), flush=True); A = []; F0 = int(np.searchsorted(days, np.datetime64("2010-01-01")))
    def add(ty, j, k):
        q = pd.DataFrame(dict(j=np.asarray(j, "i8"), k=np.asarray(k, "i8"))).drop_duplicates().sort_values(["j", "k"]); q["since"] = q.groupby("j").k.diff().fillna(9999).astype("i4"); q = q[(q.k >= F0) & (q.k < T)]; q = q[ok[q.k.values, q.j.values]]; q["ty"] = ty
        if len(q) >= 150: A.append(q)
    k = pd.read_parquet(W / "k8.parquet"); k["items"] = k["items"].fillna(""); h = pd.to_datetime(k.et); fri = ((h.dt.weekday == 4) & (h.dt.hour >= 17)).values; am = k.am.fillna(False).astype(bool).values; add("8-K amended", k.j[am], k.k[am]); add("8-K Friday evening", k.j[fri & ~am], k.k[fri & ~am]); k = k[~am]; I = k["items"].values; M = {i: np.array([i in s for s in I]) for i in ITEMS}
    for i in ITEMS: add("8-K " + i, k.j[M[i]], k.k[M[i]])
    for a, b in combinations(ITEMS, 2): m = M[a] & M[b]; add(f"8-K {a}+{b}", k.j[m], k.k[m])
    for a in ("3.02", "1.01", "2.03", "5.02"):
        for b in ("2.03", "2.01", "9.01x"):
            if a != b and b in M: m = M[a] & ~M[b]; add(f"8-K {a} not {b}", k.j[m], k.k[m])
    m = M["3.02"] & M["1.01"] & ~M["2.03"]; add("8-K 3.02+1.01 not 2.03", k.j[m], k.k[m]); del k, M
    c = duckdb.connect(); c.execute("set memory_limit='700MB'; set threads=2")
    for nm, fs in FORMS.items():
        if nm in ("8-K", "8-K/A", "UPLOAD", "CORRESP", "424B2", "FWP"): continue
        q = ",".join(f"'{x}'" for x in fs); f = c.execute(f"select distinct cik, fd from '{F}/cat.parquet' where form in ({q}) and fd>='2009-01-01'").df(); f["j"] = f.cik.map(JX); f = f[f.j.notna()]; add("form " + nm, f.j, after_date(f.fd))
    for s in sorted({Path(x).name.rsplit("_", 1)[0] for x in glob.glob(str(W / "fts/*.parquet"))}):
        f = duckdb.sql(f"select distinct cik, fd from read_parquet('{W}/fts/{s}_*.parquet', union_by_name=true) where cik is not null").df(); f["j"] = f.cik.str.zfill(10).map(JX); f = f[f.j.notna()]; add("says " + s, f.j, after_date(pd.to_datetime(f.fd)))
    a = pd.concat(A, ignore_index=True); u = a[["j", "k"]].drop_duplicates(); print("types", a.ty.nunique(), "rows", len(a), "company-sessions", len(u), flush=True)
    e = features(u, hs=(5, 21, 63, 126)); e["m63"] = cells(e); FE = feemat(); e["fee"] = FE[e.k.values, e.j.values]; e["age"] = e.k - agecol()[e.j]
    s = np.full(len(e), np.nan)
    for j, ix in e.groupby("j").groups.items(): c_ = np.array(CS[:, j], "f8"); a_ = e.ent.values[ix]; s[ix] = np.expm1(c_[np.minimum(a_ + 63, T)] - c_[a_ + 1])
    e["a63"] = np.clip(s, -1, 3) - e.m63; e["o"] = np.arange(len(e)); e.to_parquet(W / "lib_e.parquet"); a.merge(e[["j", "k", "o"]], on=["j", "k"])[["o", "ty", "since"]].to_parquet(W / "lib_t.parquet")
if __name__ == "__main__": main()
