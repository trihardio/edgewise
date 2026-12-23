"""Cisco Umbrella top-1M DNS list (daily since 2017, on the playground 1-2 days late) -> per id: every host under the company's or coin's own domain.
fetch_umb.py us|coin.  us = one row a week (Monday date), coin = one row a day.  s = sum of 1e6/rank over hosts (a volume proxy), mr = best rank, n = hosts listed."""
import sys; sys.dont_write_bytecode = True
import re, time, urllib.parse
from pathlib import Path
import pandas as pd
from ch import q, esc
ME = Path(__file__).parent; kind = sys.argv[1]; D = ME / f"data/umb_{kind}"; D.mkdir(exist_ok=True)
TWO = re.compile(r"\.(co|com|org|net|gov|ac|or|go)\.[a-z]{2}$")
SHARED = {"google.com", "github.com", "medium.com", "twitter.com", "x.com", "facebook.com", "t.me", "wordpress.com", "linktr.ee", "gitbook.io", "github.io", "notion.site", "yahoo.com", "youtube.com", "instagram.com", "linkedin.com", "discord.com", "gitbook.com", "wixsite.com", "vercel.app", "pump.fun", "ethereum.org", "binance.com"}
def base(u):
    h = urllib.parse.urlparse(u if "://" in u else "http://" + u).netloc.lower().split(":")[0].strip("."); p = h.split("."); return ".".join(p[-3:]) if TWO.search(h) else ".".join(p[-2:])
if kind == "us":
    w = pd.read_csv(ME / "data/wd_web.csv").merge(pd.read_csv(ME / "data/map_us.csv")[["j", "title"]], on="title").rename(columns={"j": "id"}); w["b"] = w.web.map(base)
else:
    m = pd.read_csv(ME / "data/map_coin.csv"); w = m.assign(b=m.web.fillna("").str.split("|")).explode("b"); w["id"] = w.sym; w = w[w.b != ""]; w["b"] = w.b.map(base)
w = w[~w.b.isin(SHARED - ({"google.com", "yahoo.com", "x.com"} if kind == "us" else set()))].drop_duplicates(["id", "b"]); w = w[w.groupby("b").id.transform("nunique") <= (1 if kind == "us" else 2)]; w.to_csv(ME / f"data/umb_{kind}_map.csv", index=False)
B = sorted(w.b.unique()); L = ",".join(f"'{esc(b)}'" for b in B); per = "toMonday(date)" if kind == "us" else "date"; print(kind, w.id.nunique(), "ids", len(B), "domains", flush=True)
for y in range(2017, 2027):
    f = D / f"{y}.parquet"
    if f.exists(): continue
    t0 = time.time(); d = q(f"""select b, {per} d, toFloat32(sum(1e6/rank)) s, min(rank) mr, count() n, uniqExact(date) nd from
 (select date, rank, cutToFirstSignificantSubdomain(domain) b from datasets.cisco_umbrella where date>='{y}-01-01' and date<'{y + 1}-01-01') where b in ({L}) group by b, d order by b, d""")
    d.to_parquet(f); print(y, len(d), d.b.nunique(), round(d.attrs.get("mb", 0), 1), "MB", round(time.time() - t0), "s", flush=True)
a = pd.concat([pd.read_parquet(D / f"{y}.parquet") for y in range(2017, 2027)]); a["d"] = pd.to_datetime(a.d); a.to_parquet(ME / f"data/umb_{kind}.parquet"); print("done", len(a))
