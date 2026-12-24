from base import *; import duckdb, glob
J, F, et = releases(); h = (et - et.astype("datetime64[D]")).astype(int) // 3600; mo = et.astype("datetime64[M]").astype(int) % 12; y = et.astype("datetime64[Y]").astype(int) + 1970
print("2.02 by hour, winter / summer:", np.bincount(h[np.isin(mo, (0, 1, 11))], minlength=24)[5:23], np.bincount(h[np.isin(mo, (4, 6, 7))], minlength=24)[5:23]); print("2.02 by year", dict(zip(*np.unique(y, return_counts=True))))
a = np.load(RS / "round20/review_us_fundamentals/data/evL_a.npz", allow_pickle=True); print("fact names", [str(x) for x in a["names"]])
at = np.load(RV / "attack.npz"); mc = at["L_mc"]; print("live score rows by size", np.histogram(mc, [0, 5e7, 3e8, 5e8, 2e9, 1e13])[0], "years", dict(zip(*np.unique(yr[at["L_a"].astype(int)], return_counts=True))))
q = duckdb.sql(f"select substr(filename,-15,7) mo, count(*) n, count(distinct s) names, min(k) k0, max(k) k1, avg((k<-240 and k>=-480)::int) ev, avg((volume is null)::int) nov from read_parquet('{H_.parent}/ndx_earnings/data/min3/*.parquet', filename=true, union_by_name=true) group by 1 order by 1").df(); print(len(q)); print(q.iloc[::9].to_string())
