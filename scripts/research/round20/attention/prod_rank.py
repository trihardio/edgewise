"""Products, brands and shows of listed US companies (Wikidata: maker, developer, publisher, owner, parent, operator, network, studio) -> which of them people read.
Views in 5 sample weeks rank the products of each company; the most read 25 go to the full download. A product that was never read cannot move the company's sum."""
import sys; sys.dont_write_bytecode = True
import glob, os, time
from pathlib import Path
import pandas as pd
from ch import q, esc
ME = Path(__file__).parent; m = pd.read_csv(ME / "data/map_us.csv", dtype=str)[["j", "cik", "title"]]
a = pd.concat([pd.read_csv(f, dtype=str, keep_default_na=False).assign(p=os.path.basename(f)[:-4]) for f in glob.glob(str(ME / "data/prod/P*.csv"))]); a = a[a.title.notna() & (a.title != "")]
a["cik"] = a.cik.str.zfill(10); a = a.merge(m[["j", "cik"]].drop_duplicates("cik"), on="cik"); a = a[~a.title.isin(m.title)]          # a listed subsidiary counts for itself
n = a.drop_duplicates(["j", "title"]).groupby("title").j.transform("nunique"); a = a.drop_duplicates(["j", "title"]); a = a[n <= 2].copy(); a["path"] = a.title.str.replace(" ", "_")
print("pairs", len(a), "titles", a.path.nunique(), "companies", a.j.nunique(), flush=True)
P = sorted(a.path.unique()); out = []; W = ["2016-06-06", "2018-11-05", "2021-03-01", "2023-06-05", "2025-10-06"]
when = " or ".join(f"(time>='{w} 00:00:00' and time<'{pd.Timestamp(w) + pd.Timedelta(days=7):%Y-%m-%d} 00:00:00')" for w in W)
for i in range(0, len(P), 2500):
    f = ME / f"data/prod/rank_{i}.parquet"
    if not f.exists():
        t0 = time.time(); L = ",".join(f"'{esc(p)}'" for p in P[i:i + 2500])
        d = q(f"select path, toYear(time) y, sum(hits) h from datasets.wikistat where path in ({L}) and project='en' and ({when}) group by path, y"); d.to_parquet(f); print(i, len(d), round(time.time() - t0), "s", flush=True)
    out.append(pd.read_parquet(f))
r = pd.concat(out).groupby("path").h.agg(["max", "sum"]).reset_index(); a = a.merge(r, on="path"); a = a[a["max"] >= 200]; a["rk"] = a.groupby("j")["sum"].rank(ascending=False, method="first"); a.to_csv(ME / "data/prod_rank.csv", index=False)
print("read at all", a.path.nunique(), "companies", a.j.nunique(), {k: a[a.rk <= k].path.nunique() for k in (5, 10, 25, 50)}); print(a.sort_values("sum", ascending=False).head(12)[["j", "title", "p", "sum"]].to_string())
