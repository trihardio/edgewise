"""Activist 13D filings on closed-end funds, from SEC full-text search (free, honest user agent, one request at a time). -> data/activist.parquet"""
import sys, pathlib, urllib.parse, pandas as pd
H = pathlib.Path(__file__).parent; D = H / "data"; sys.path.insert(0, str(H.parent / "us_text"))
import fts
WHO = ["Saba Capital Management", "Bulldog Investors", "Karpus Management", "Special Opportunities Fund", "City of London Investment", "Western Investment", "Phillip Goldstein", "Relative Value Partners", "Ancora Advisors", "RiverNorth Capital"]
rows = []
for w in WHO:
    o = D / f"act_{w.split()[0]}.parquet"
    if o.exists(): continue
    out = []; f = 0
    while f < 3000:
        d = fts.js("https://efts.sec.gov/LATEST/search-index?" + urllib.parse.urlencode({"q": f'"{w}"', "forms": "SC 13D,SC 13D/A,SCHEDULE 13D,SCHEDULE 13D/A"}) + f"&from={f}"); tot = d["hits"]["total"]["value"]; hh = d["hits"]["hits"]
        for h in hh: s = h["_source"]; out.append((w, s["adsh"], s["file_date"], s["form"], "|".join(s["ciks"]), "|".join(s["display_names"])))
        f += 100
        if f >= tot or not hh: break
    x = pd.DataFrame(out, columns=["who", "an", "fd", "form", "ciks", "names"]).drop_duplicates("an"); x.to_parquet(o); print(w, tot, len(x), x.fd.min() if len(x) else "", x.fd.max() if len(x) else "", flush=True)
