"""The same market and crisis articles in 24 other languages (langlinks of the English ones), daily views 2015-05..now -> data/wiki_lang.parquet"""
import sys; sys.dont_write_bytecode = True
import json, time, urllib.parse
from pathlib import Path
import pandas as pd
from net import get
from ch import q, esc
ME = Path(__file__).parent; LG = "ja ko de id tr pt fr it es sv nl pl he el da no fi th vi".split(); f = ME / "data/lang_map.csv"
KEY = "Stock market crash|Wall Street Crash of 1929|Dot-com bubble|Economic bubble|Recession|Great Depression|2008 financial crisis|Financial crisis|Inflation|Hyperinflation|Stagflation|Deflation|Unemployment|Bank run|Bankruptcy|Short (finance)|Sovereign default|Stock market|Stock|Stock exchange|Bond (finance)|Option (finance)|Dividend|Exchange-traded fund|Hedge fund|S&P 500|Dow Jones Industrial Average|Nasdaq Composite|Interest rate|Debt|DAX|CAC 40|Nikkei 225|KOSPI|Hang Seng Index|FTSE MIB|IBEX 35|AEX index|OMX Stockholm 30|WIG20|BIST 100|IDX Composite|Ibovespa|FTSE 100 Index|Warren Buffett|Investment fund|Speculation|Investment|Bear market|Market trend".split("|")
if not f.exists():
    rows = []
    for i in range(0, len(KEY), 25):
        c = {}
        while True:
            d = json.loads(get("https://en.wikipedia.org/w/api.php?" + urllib.parse.urlencode({**dict(action="query", prop="langlinks", titles="|".join(KEY[i:i + 25]), lllimit="500", format="json", formatversion="2", redirects="1"), **c}), pause=1.5))
            rows += [(p["title"], l["lang"], l["title"]) for p in d["query"]["pages"] for l in p.get("langlinks", []) if l["lang"] in LG]; c = d.get("continue", {})
            if not c: break
    pd.DataFrame(rows, columns=["en", "lang", "title"]).drop_duplicates().to_csv(f, index=False)
m = pd.read_csv(f); m["path"] = m.title.str.replace(" ", "_"); print(len(m), m.lang.value_counts().to_dict(), flush=True); m["g"] = range(len(m))
for tb, name, t0 in (("wikistat", "wiki_lang", "2015-05-01"),):                     # the 2007-2013 copy was dropped: the English fresh test had already failed
    D = ME / "data" / name; D.mkdir(exist_ok=True)
    for l in LG:
        x = m[m.lang == l]; p = D / f"{l}.parquet"
        if p.exists(): continue
        s = time.time(); L = ",".join(f"'{esc(k)}'" for k in x.path); d = q(f"select path, toDate(time + interval 4 hour) d, toUInt32(sum(hits)) h from datasets.{tb} where path in ({L}) and project='{l}' and time>='{t0} 00:00:00' group by path, d order by path, d")
        d["lang"] = l; d.merge(x[["path", "en"]], on="path").drop(columns="path").to_parquet(p); print(name, l, len(x), len(d), round(time.time() - s), "s", flush=True)
    a = pd.concat([pd.read_parquet(p) for p in D.glob("*.parquet")]); a["d"] = pd.to_datetime(a.d); a.to_parquet(ME / f"data/{name}.parquet")
