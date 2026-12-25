"""The same question as get_brand.py asked month by month (up to 12 brands joined with OR), for approvals not asked yet. A hit counts for a brand approved 0 to 6 days before the filing date; with two candidates the brand is not known (b = both). -> data/hits_<typ>m.parquet"""
import sys, datetime as dt, urllib.parse, pandas as pd, time; from pathlib import Path
H = Path(__file__).resolve().parent; sys.path.insert(0, str(H.parents[1] / "round20/us_text")); from fts import js
typ = sys.argv[1]; out = H / f"data/hits_{typ}m.parquet"; a = pd.read_parquet(H / "data/appr.parquet"); a = a[(a.typ == typ) & (a.brand != "") & ~a.cls.str.contains("Medical Gas")].copy(); a["b"] = a.brand.str.split("|").str[0].str.replace('"', ""); a = a.drop_duplicates(["b", "d"])
o = H / f"data/hits_{typ}.parquet"; done = set(zip(pd.read_parquet(o).b, pd.read_parquet(o).d)) if o.exists() else set(); a = a[[(b, d) not in done for b, d in zip(a.b, a.d)]].sort_values("d", ascending=False); L = [a.iloc[i:i + 10] for i in range(0, len(a), 10)]; r = []; print(len(a), "approvals in", len(L), "questions", flush=True)
for i, g in enumerate(L):
    t0 = time.time(); q = " OR ".join(f'"{b}"' for b in g.b.unique()); f = 0; tot = 1
    while f < tot and f < 600:
        d = js("https://efts.sec.gov/LATEST/search-index?" + urllib.parse.urlencode({"q": q, "forms": "8-K", "dateRange": "custom", "startdt": g.d.min().date(), "enddt": g.d.max().date() + dt.timedelta(6)}) + f"&from={f}"); tot = d["hits"]["total"]["value"]; hh = d["hits"]["hits"]; f += 100
        if not hh: break
        for h in hh:
            s = h["_source"]; fd = pd.Timestamp(s["file_date"]); c_ = g[(g.d <= fd) & (g.d >= fd - pd.Timedelta(days=6))]
            for c in s["ciks"]:
                if len(c_): r.append(dict(b="|".join(c_.b), d=c_.d.max(), nb=len(c_), cik=c, an=s["adsh"], fd=s["file_date"], form=s["form"], ftype=s.get("file_type"), items=",".join(s.get("items") or []), sic=",".join(s.get("sics") or []), name="|".join(s["display_names"]), sc=h["_score"], doc=h["_id"].split(":")[1]))
    print(i, g.d.max().date(), tot, len(r), round(time.time() - t0, 1), flush=True)
    if i % 10 == 9 or i == len(L) - 1: p = out.with_suffix(".part"); pd.DataFrame(r).to_parquet(p); p.rename(out)
print("done", len(r))
