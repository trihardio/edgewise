"""Binance perp -> coin name, website domains, GitHub owners. Source: CoinPaprika (keeps dead coins), checked by price against the perp itself."""
import sys; sys.dont_write_bytecode = True
import json, re, urllib.parse
import net
from pathlib import Path
import numpy as np, pandas as pd
ME = Path(__file__).parent; R17 = ME.parents[1] / "round17/data"; C = ME / "data/paprika"; C.mkdir(exist_ok=True)
def get(u, f):
    f = C / f
    if not f.exists(): f.write_bytes(net.get(u, pause=.4) or b"{}")
    return json.loads(f.read_text())
allc = pd.DataFrame(get("https://api.coinpaprika.com/v1/coins", "_coins.json")); print("paprika coins", len(allc), "active", allc.is_active.sum())
tick = get("https://api.coinpaprika.com/v1/tickers", "_tickers.json"); cap = {t["id"]: t["quotes"]["USD"]["market_cap"] or 0 for t in tick}
cols = [k for k in pd.read_parquet(R17 / "close.parquet", columns=None).columns if k.startswith("binance:")]
base = lambda k: re.sub(r"^(1000000|10000|1000|1M)", "", re.sub(r"(USDT|USDC|BUSD)$", "", k.split(":")[1]))
allc["cap"] = allc.id.map(cap).fillna(0); allc["rank0"] = allc["rank"].replace(0, 10**9); rows = []
by = {s: g.sort_values(["cap", "rank0"], ascending=[False, True]) for s, g in allc.groupby(allc.symbol.str.upper())}
for k in cols:
    b = base(k); g = by.get(b.upper())
    if g is None: rows.append((k, b, None, None, None, None, None)); continue
    d = get(f"https://api.coinpaprika.com/v1/coins/{g.id.iloc[0]}", g.id.iloc[0] + ".json"); L = d.get("links") or {}
    web = [urllib.parse.urlparse(u).netloc.lower().removeprefix("www.") for u in L.get("website", [])]
    gh = [m.group(1).lower() for u in L.get("source_code", []) if (m := re.search(r"github\.com/([^/?#]+)", u))]
    rows.append((k, b, g.id.iloc[0], d.get("name"), "|".join(dict.fromkeys(web)), "|".join(dict.fromkeys(gh)), len(g)))
m = pd.DataFrame(rows, columns="sym base id name web gh n".split()); m.to_csv(ME / "data/map_coin.csv", index=False)
print(len(m), "mapped", m.id.notna().sum(), "web", (m.web.fillna("") != "").sum(), "gh", (m.gh.fillna("") != "").sum()); print("none:", m.base[m.id.isna()].tolist()[:80])
