"""Company tenders for own shares with an odd-lot preference (holders of under 100 shares are bought in full, before anyone is cut back), and the price finally paid. SEC full-text search + the results press release. One request at a time."""
import sys, pathlib, re, html, time, json, http.client, gzip, urllib.parse, pandas as pd
H = pathlib.Path(__file__).parent; D = H / "data"; sys.path.insert(0, str(H.parent / "us_text"))
import fts
def hits(q, forms="SC TO-I,SC TO-I/A", a="2009-06-01", b="2026-12-22"):
    out, f = [], 0
    while True:
        d = fts.js("https://efts.sec.gov/LATEST/search-index?" + urllib.parse.urlencode({"q": q, "forms": forms, "dateRange": "custom", "startdt": a, "enddt": b}) + f"&from={f}"); h = d["hits"]["hits"]
        for x in h: s = x["_source"]; out.append((x["_id"].split(":")[0], x["_id"].split(":")[1], s["file_date"], s["form"], s.get("file_type"), s["ciks"][0], s["display_names"][0]))
        f += 100
        if f >= min(d["hits"]["total"]["value"], 9900) or not h: break
    return pd.DataFrame(out, columns=["an", "file", "fd", "form", "ft", "cik", "name"])
con = [None]
def doc(u):
    for i in range(6):
        time.sleep(.35)
        try:
            if con[0] is None: con[0] = http.client.HTTPSConnection("www.sec.gov", timeout=30)
            con[0].request("GET", u, headers={"User-Agent": "paper-research-reader", "Accept-Encoding": "gzip"}); r = con[0].getresponse(); b = r.read()
            if r.status == 200: b = gzip.decompress(b) if r.headers.get("Content-Encoding") == "gzip" else b; return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", b.decode("utf8", "ignore"))))
            if r.status == 404: return ""
            time.sleep(20 * (i + 1))
        except Exception: con[0] = None; time.sleep(2 * (i + 1))
    return ""
if __name__ == "__main__":
    f = D / "odd_hits.parquet"
    if not f.exists():
        a = pd.concat([hits('"odd lots"', "SC TO-I", f"{y}-01-01", f"{y}-12-31") for y in range(2010, 2027)]).assign(k="odd"); b = hits('"final results" "purchase price"').assign(k="fin"); x = pd.concat([a, b]); x.to_parquet(f)
    x = pd.read_parquet(f); x["fd"] = pd.to_datetime(x.fd); o = x[(x.k == "odd") & (x.form == "SC TO-I")].drop_duplicates("an").sort_values("fd"); fin = x[x.k == "fin"]; print("offers with odd lots", len(o), o.cik.nunique(), "results documents", len(fin), flush=True); rows = []
    PX = re.compile(r"(?:purchase price|price) of (?:US)?\$ ?([\d,]+(?:\.\d+)?) (?:net )?(?:per|for each|a) (?:share|ordinary|common|class|unit|ads)", re.I); RG = re.compile(r"not (?:greater|more|higher) than \$ ?([\d,.]+\d)(?: per share)? (?:nor|and not|or) (?:less|lower) than \$ ?([\d,.]+\d)", re.I)
    for q in o.itertuples():
        g = fin[(fin.cik == q.cik) & (fin.fd > q.fd + pd.Timedelta(days=18)) & (fin.fd < q.fd + pd.Timedelta(days=130))].copy(); r = dict(cik=q.cik, name=q.name, d0=q.fd, an=q.an)
        if len(g):
            g["e"] = ~g.ft.fillna("").str.startswith("EX-99"); z = g.sort_values(["fd", "e"], ascending=[False, True]).iloc[0]; t = doc(f"/Archives/edgar/data/{int(z.cik)}/{z.an.replace('-', '')}/{z.file}"); p = PX.findall(t); m = RG.search(t); r |= dict(dfin=z.fd, px=p[0] if p else None, n=len(p), hi=m.group(1) if m else None, lo=m.group(2) if m else None, odd="odd lot" in t.lower(), prorate="prorat" in t.lower() or "proration" in t.lower(), txt=t[:1500])
        rows.append(r)
    e = pd.DataFrame(rows); e.to_parquet(D / "odd_events.parquet"); print("with a result", e.dfin.notna().sum(), "with a price", e.px.notna().sum(), flush=True)
