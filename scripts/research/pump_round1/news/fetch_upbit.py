"""Fetch Upbit trade announcements (titles + first_listed_at) and live market list into data/cache/news_events/. Plain client name."""
import json, time, urllib.request
from pathlib import Path
ROOT = Path(__file__).resolve().parents[4]
OUT = ROOT / "data" / "cache" / "news_events"; OUT.mkdir(parents=True, exist_ok=True)
UA = {"User-Agent": "Edgewise-research"}
def get(u):
    with urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=30) as r:
        return json.loads(r.read())
notes, p = [], 1
while True:
    j = get(f"https://api-manager.upbit.com/api/v1/announcements?os=web&page={p}&per_page=20&category=trade")
    n = j["data"]["notices"]
    if not n: break
    notes += n; tp = j["data"]["total_pages"]
    if p >= tp: break
    p += 1; time.sleep(0.25)
(OUT / "upbit_trade_notices.json").write_text(json.dumps(notes, ensure_ascii=False))
print(len(notes), "notices; oldest", min(x["first_listed_at"] for x in notes), "newest", max(x["first_listed_at"] for x in notes))
(OUT / "upbit_markets_live.json").write_text(json.dumps(get("https://api.upbit.com/v1/market/all?isDetails=false"), ensure_ascii=False))
