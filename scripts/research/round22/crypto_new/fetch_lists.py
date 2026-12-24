"""Which coin traded on which exchange from when to when: Tardis.dev's public symbol lists, one request an exchange, no key. data/venues.parquet"""
import json, time, urllib.error, urllib.request
from pathlib import Path
import pandas as pd
D = Path(__file__).resolve().parent / "data"; u = lambda q: json.load(urllib.request.urlopen(urllib.request.Request("https://api.tardis.dev/v1/" + q, headers={"User-Agent": "paper-research-reader"}), timeout=60)); r = []
for e in u("exchanges"):
    try: x = u("exchanges/" + e["id"])
    except urllib.error.HTTPError as h: print(e["id"], h.code); continue
    s = x.get("availableSymbols") or (x.get("datasets") or {}).get("symbols") or []
    for q in s: r.append((e["id"], q["id"], q.get("type"), q.get("availableSince"), q.get("availableTo")))
    print(e["id"], x.get("availableSince", "")[:10], len(s), flush=True); time.sleep(.5)
pd.DataFrame(r, columns="ex id type since to".split()).to_parquet(D / "venues.parquet")
