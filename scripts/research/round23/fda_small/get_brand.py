"""For every approval: which listed companies filed an 8-K naming the brand and FDA within six days of it (SEC full-text search). -> data/hits_<ORIG|SUPPL>.parquet (one row per approval and filing document; a row without cik = asked, nothing found)"""
import sys, datetime as dt, urllib.parse, pandas as pd; from pathlib import Path
H = Path(__file__).resolve().parent; sys.path.insert(0, str(H.parents[1] / "round20/us_text")); from fts import js
typ = sys.argv[1]; out = H / f"data/hits_{typ}.parquet"; a = pd.read_parquet(H / "data/appr.parquet"); a = a[(a.typ == typ) & (a.brand != "")]
a = a[~a.cls.str.contains("Medical Gas")]
a["b"] = a.brand.str.split("|").str[0].str.replace('"', ""); a = a.drop_duplicates(["b", "d"]).sort_values("d", ascending=False)
if typ == "SUPPL":   # large sponsors are of no use here; the names are today's owners, so a small owner of the past can be hidden behind a large one
    big = "PFIZER|NOVARTIS|MERCK|GLAXO|ASTRAZENECA|SANOFI|LILLY|BRISTOL|ABBVIE|JANSSEN|GENENTECH|ROCHE|BAYER|BOEHRINGER|TAKEDA|NOVO|AMGEN|GILEAD|TEVA|J AND J|VIIV|ASTELLAS|DAIICHI|EISAI|OTSUKA|WYETH|BAXTER|FRESENIUS|HOSPIRA|ALLERGAN|REGENERON|BIOGEN|CSL|GE HEALTH|BRACCO"; a = a[~a.sp.str.upper().str.contains(big)]
r = pd.read_parquet(out).to_dict("records") if out.exists() else []; done = {(x["b"], x["d"]) for x in r}; todo = [(b, d) for b, d in zip(a.b, a.d) if (b, d) not in done]; print(len(todo), "to ask", flush=True)
def save(): p = out.with_suffix(".part"); pd.DataFrame(r).to_parquet(p); p.rename(out)
for i, (b, d) in enumerate(todo):
    u = "https://efts.sec.gov/LATEST/search-index?" + urllib.parse.urlencode({"q": f'"{b}" FDA', "forms": "8-K,6-K", "dateRange": "custom", "startdt": d.date(), "enddt": d.date() + dt.timedelta(6)}); hh = js(u)["hits"]["hits"]
    for h in hh:
        s = h["_source"]
        for c in s["ciks"]: r.append(dict(b=b, d=d, cik=c, an=s["adsh"], fd=s["file_date"], form=s["form"], ftype=s.get("file_type"), items=",".join(s.get("items") or []), sic=",".join(s.get("sics") or []), name="|".join(s["display_names"]), sc=h["_score"], doc=h["_id"].split(":")[1]))
    if not hh: r.append(dict(b=b, d=d, cik=None))
    if i % 50 == 49: save(); print(i + 1, len(r), flush=True)
save(); print("done", len(r))
