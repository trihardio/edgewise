"""Lab page views against the official Wikimedia counts (one article, all agents) for four article months."""
import json, urllib.request, time
from rv import *
for f, i, wiki, art, s, e in (("wiki_coin", "DOGE", "en", "Dogecoin", "20241001", "20241130"), ("wiki_idx_id", "BUMI", "id", "Bumi_Resources", "20250801", "20251031"), ("wiki_idx_id", "MLPL", "id", "Multipolar", "20210501", "20210831"), ("wiki_idx_id", "MSIN", "id", "MNC_Digital_Entertainment", "20210501", "20210831"), ("wiki_coin", "XRP2", "en", "XRP_Ledger", "20241001", "20241130")):
    r = urllib.request.Request(f"https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/{wiki}.wikipedia/all-access/all-agents/{art}/daily/{s}/{e}", headers={"User-Agent": "paper-research-reader"})
    try: j = json.load(urllib.request.urlopen(r, timeout=30))["items"]
    except Exception as x: print(i, art, x); continue
    o = pd.Series({pd.Timestamp(k["timestamp"][:8]): k["views"] for k in j}); v = views([AT / f"{f}.parquet"])[i]; v = v.reindex(o.index); b = o * 20 / 24 + o.shift(1) * 4 / 24
    print(i, "sum lab", int(v.sum()), "official", int(o.sum()), "| daily corr with 4-hour shifted official", round(v.corr(b), 3), "one day later", round(v.corr(b.shift(1)), 3), "one day earlier", round(v.corr(b.shift(-1)), 3)); time.sleep(1)
