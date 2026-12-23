"""First look: late-filing notices, and how much later than a year ago a 10-Q or 10-K arrives."""
from base import *
c = duckdb.connect(); c.execute("set memory_limit='800MB'; set threads=2")
f = c.execute(f"select cik, form, fd, an from '{F}/cat.parquet' where form in ('10-K','10-Q','NT 10-K','NT 10-Q') order by cik, fd").df(); f["fd"] = pd.to_datetime(f.fd); f["j"] = f.cik.map(JX); f["k"] = after_date(f.fd)
r = f[f.form.isin(["10-K", "10-Q"])].drop_duplicates(["cik", "fd"]).reset_index(drop=True)
# the report filed 320 to 410 days earlier, nearest to 365: same quarter a year ago
a = r[["cik", "fd", "form"]].rename(columns={"fd": "fp"}); a["fd"] = a.fp + pd.Timedelta(days=365); m = pd.merge_asof(r.sort_values("fd"), a.sort_values("fd"), on="fd", by=["cik", "form"], direction="nearest", tolerance=pd.Timedelta(days=44)); m["late"] = (m.fd - m.fp).dt.days - 365
e1 = features(m[["j", "k", "form", "late"]]); e1.to_parquet(W / "e_late.parquet"); n = f[f.form.str.startswith("NT")]; e2 = features(n[["j", "k", "form"]]); e2.to_parquet(W / "e_nt.parquet")
def show(e, nm):
    for g, lab in ((slice(None), "all"), (0, "<100m"), (1, "100-500m"), (2, "0.5-2b"), (3, ">2b")):
        q = e if isinstance(g, slice) else e[e.g == g]
        if len(q) > 40: print(f"{nm:14s}{lab:9s}", " ".join("%d:%.2f(%.1f)" % (h, 100 * tstat(q[f"g{h}"], q.k)[0], tstat(q[f"g{h}"], q.k)[1]) for h in (1, 5, 21, 63, 126)), len(q))
if __name__ == "__main__":
    e2 = e2[(e2.p >= 3) & (e2.dv20 > 5e5)]; show(e2[e2.form == "NT 10-K"], "NT 10-K"); show(e2[e2.form == "NT 10-Q"], "NT 10-Q")
    q = e1[(e1.p >= 3) & (e1.dv20 > 5e5) & e1.late.notna()]
    for lo, hi in ((-44, -12), (-11, -5), (-4, -2), (-1, 1), (2, 4), (5, 11), (12, 44)): show(q[q.late.between(lo, hi)], f"late {lo}..{hi}")
