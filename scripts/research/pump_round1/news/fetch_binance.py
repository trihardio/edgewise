"""Fetch whole Binance announcement catalogs (dates + titles only) into data/cache/news_events/. Plain client name, no disguise."""
import json, sys, time, urllib.request
from pathlib import Path
ROOT = Path(__file__).resolve().parents[4]
OUT = ROOT / "data" / "cache" / "news_events"; OUT.mkdir(parents=True, exist_ok=True)
URL = "https://www.binance.com/bapi/composite/v1/public/cms/article/list/query?type=1&catalogId={c}&pageNo={p}&pageSize=50"

def get(c, p):
    req = urllib.request.Request(URL.format(c=c, p=p), headers={"User-Agent": "Edgewise-research"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read())

def fetch(c):
    arts, p, total = [], 1, None
    while True:
        try:
            j = get(c, p)
        except Exception as e:
            print(c, "page", p, "error", e); break
        cat = j["data"]["catalogs"][0]
        total = cat["total"]
        a = cat["articles"]
        if not a: break
        arts += a; p += 1
        if len(arts) >= total or p > 200: break
        time.sleep(0.4)
    (OUT / f"binance_cat{c}.json").write_text(json.dumps(arts))
    ts = [x["releaseDate"] for x in arts]
    print(c, "total", total, "got", len(arts), "pages", p - 1, "oldest", time.strftime("%Y-%m-%d", time.gmtime(min(ts)/1000)) if ts else None)

for c in sys.argv[1:]:
    fetch(int(c))
