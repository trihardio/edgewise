"""Event study of each phrase set in data/fts: first filing with the phrase in a year (new) against repeats. Prints mean return minus own size group, with t by day."""
import sys
from base import *
def load(nm):
    f = duckdb.sql(f"select cik, an, any_value(fd) fd, any_value(items) items, string_agg(distinct ftype,'|') ft from '{W}/fts/{nm}_*.parquet' where form='8-K' group by 1,2 order by 1,3").df(); f["cik"] = f.cik.str.zfill(10); f["j"] = f.cik.map(JX); f = f[f.j.notna()]; f["j"] = f.j.astype(int); f["fd"] = pd.to_datetime(f.fd)
    f["k"] = after_date(f.fd); f = f.sort_values(["j", "fd"]); f["since"] = f.groupby("j").fd.diff().dt.days.fillna(9999); return f.drop_duplicates(["j", "k"])
def line(q, col="g", hs=(1, 5, 21, 63, 126)): return " ".join("%d:%.2f(%.1f)" % (h, 100 * tstat(q[f"{col}{h}"], q.k)[0], tstat(q[f"{col}{h}"], q.k)[1]) for h in hs) + f" n{len(q)}"
if __name__ == "__main__":
    for nm in sys.argv[1:]:
        e = features(load(nm)[["j", "k", "items", "since", "ft"]]); e.to_parquet(W / f"e_{nm}.parquet"); e = e[(e.p >= 2) & (e.mc > 5e7)]; print("##", nm, e.k.min() and str(days[e.k.min()]), str(days[e.k.max()]))
        for lab, m in (("new", e.since > 365), ("repeat", e.since <= 365)):
            q = e[m]; print(f"{lab:8s}", "day0 %.2f" % (100 * q.gap.clip(-1, 1).mean()), line(q)); print("   minus IWM  ", line(q, "x"))
            for g, l in enumerate(("<100m", "100-500m", "0.5-2b", ">2b")):
                if (q.g == g).sum() > 60: print(f"   {l:9s}", line(q[q.g == g]))
