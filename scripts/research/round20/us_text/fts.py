"""Phrase search over SEC full text (efts.sec.gov, free, 2001 on; honest user agent, one request at a time, at most 2 a second).
pull(name, query, forms, y0, y1) -> data/fts/<name>_<year>.parquet: cik, an, fd, form, ftype, items. A window over 10,000 hits is halved (the service stops there)."""
import datetime as dt, gzip, json, sys, time, http.client, urllib.parse
from pathlib import Path
import pandas as pd
D = Path(__file__).parent / "data/fts"; D.mkdir(parents=True, exist_ok=True); last = [0.0]; nreq = [0]; con = [None]
def js(u, tries=40):
    """one kept-open connection: on this weak link most of the time goes into opening new ones"""
    for i in range(tries):
        time.sleep(max(0, .5 - (time.monotonic() - last[0]))); last[0] = time.monotonic(); nreq[0] += 1
        try:
            if con[0] is None: con[0] = http.client.HTTPSConnection("efts.sec.gov", timeout=25)
            con[0].request("GET", u[len("https://efts.sec.gov"):], headers={"User-Agent": "paper-research-reader", "Accept-Encoding": "gzip"}); r = con[0].getresponse(); b = r.read()
            if r.status == 200: return json.loads(gzip.decompress(b) if r.headers.get("Content-Encoding") == "gzip" else b)
            time.sleep(60 * (i + 1) if r.status in (403, 429) else 5)
        except Exception: con[0] = None; time.sleep(min(3 * (i + 1), 30))
    raise SystemExit("gave up on " + u)
def window(q, forms, a, b):
    base = "https://efts.sec.gov/LATEST/search-index?" + urllib.parse.urlencode({"q": q, "forms": forms, "dateRange": "custom", "startdt": a, "enddt": b}); out = []; f = 0
    while True:
        d = js(base + f"&from={f}"); tot = d["hits"]["total"]["value"]
        if tot >= 10000 and a < b:
            m = a + (b - a) // 2; return window(q, forms, a, m) + window(q, forms, m + dt.timedelta(1), b)
        for h in d["hits"]["hits"]:
            s = h["_source"]
            for c in s["ciks"]: out.append((c, s["adsh"], s["file_date"], s["form"], s.get("file_type"), ",".join(s.get("items") or [])))
        f += 100
        if f >= tot or not d["hits"]["hits"]: return out
def pull(name, q, forms, y0, y1):
    for y in range(y0, y1 + 1):
        o = D / f"{name}_{y}.parquet"
        if o.exists(): continue
        t = time.time(); x = pd.DataFrame(window(q, forms, dt.date(y, 1, 1), min(dt.date(y, 12, 31), dt.date(2026, 12, 22))), columns=["cik", "an", "fd", "form", "ftype", "items"]).drop_duplicates()
        p = o.with_suffix(".part"); x.to_parquet(p, compression="zstd"); p.rename(o); print(name, y, len(x), nreq[0], round(time.time() - t), flush=True)
if __name__ == "__main__": pull(sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5]))
