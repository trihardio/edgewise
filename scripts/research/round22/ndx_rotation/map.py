"""Every member spell -> a price column. 1) SEC issuer (CIK) in round 19's survivor-free panel, by the ticker on its Form 4s at that time; 2) Yahoo ticker where no Form 4 exists (foreign companies)."""
import duckdb, numpy as np, pandas as pd
from walk import spells, D
O19 = D.parents[2] / "round19/us_factory/data"
if __name__ == "__main__":
    m, bad, size = spells(); m = m[m.b > "2010-01-01"].reset_index(drop=True); m["id"] = m.index
    print([x for x in bad if x[1] != "rename"], len(m)); z = np.load(O19 / "meta.npz"); days, ciks, LAST, YS = z["days"], z["ciks"].astype(str), z["LAST"], z["YS"].astype(str)
    c = duckdb.connect(); c.register("m", m[["id", "tk", "a", "b"]].assign(s=m.tk.str.replace(r"[^A-Z]", "", regex=True)))
    x = c.execute(f"""select id, k.cik, k.tk, sum(n) n, min(k.a) a0, max(k.b) b0, max(greatest(0,date_diff('day',greatest(m.a::date,k.a::date-200),least(m.b::date,k.b::date+400)))) ov
      from m join '{O19}/tk.parquet' k on regexp_replace(k.tk,'[^A-Z]','','g')=m.s where greatest(m.a::date,k.a::date-200)<least(m.b::date,k.b::date+400) group by 1,2,3""").df()
    x["cik"] = x.cik.astype(str); ix = {k: i for i, k in enumerate(ciks)}; x["j"] = x.cik.map(ix); x = x[x.j.notna()].sort_values(["ov", "n"], ascending=False).drop_duplicates("id").set_index("id"); m["j"] = m.id.map(x.j); m["cik"] = m.id.map(x.cik)
    P = np.load(O19 / "P.npy", mmap_mode="r"); T = len(days); cov = []
    for r in m.itertuples():
        i0, i1 = np.searchsorted(days, np.datetime64(max(r.a, pd.Timestamp("2010-01-01")), "D")), min(T, np.searchsorted(days, np.datetime64(min(r.b, pd.Timestamp("2026-12-22")), "D")))
        cov.append(np.isfinite(P[i0:i1, int(r.j)]).mean() if r.j == r.j and i1 > i0 else 0)
    m["cov"] = cov; m["ys"] = [YS[int(j)] if j == j else "" for j in m.j]; m.to_parquet(D / "map.parquet"); w = m[(m["cov"] < .9)]
    print("spells", len(m), "issuer found", m.j.notna().sum(), "cov<.9", len(w)); print(w[["tk", "a", "b", "cik", "cov", "ys"]].round(2).to_string(index=False)[:3400])
