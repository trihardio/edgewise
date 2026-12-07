"""Scout 2g: DefiLlama stablecoin API depth; plus the free parts relevant to supply / FDV (coins.llama.fi prices, /protocols mcap)."""
import json
from datetime import datetime, timezone
import probe_lib as P
dt = lambda t: datetime.fromtimestamp(int(t), timezone.utc).strftime("%Y-%m-%d")
def jget(url, params=None):
    r = P.get(url, params=params, gap=0.4)
    try:
        return (None if r is None else r.status_code), r.json(), r
    except Exception:
        return (None if r is None else r.status_code), None, r
st, d, r = jget("https://stablecoins.llama.fi/stablecoincharts/all")
print("stablecoincharts/all", st, len(r.content), "rows", len(d or []), "first", d[0]["date"] and dt(d[0]["date"]), "last", dt(d[-1]["date"]), "keys", sorted(d[0].keys()), "first row", {k: (v if not isinstance(v, dict) else list(v.items())[:1]) for k, v in d[0].items()}, flush=True)
st, d, r = jget("https://stablecoins.llama.fi/stablecoincharts/Ethereum"); print("stablecoincharts/Ethereum", st, len(d or []), dt(d[0]["date"]) if d else None, flush=True)
st, d, r = jget("https://stablecoins.llama.fi/stablecoincharts/all", {"stablecoin": 1}); print("stablecoincharts/all?stablecoin=1 (USDT)", st, len(d or []), dt(d[0]["date"]) if d else None, flush=True)
st, d, r = jget("https://stablecoins.llama.fi/stablecoins", {"includePrices": "true"}); print("stablecoins list", st, len((d or {}).get("peggedAssets", [])), sorted(d["peggedAssets"][0].keys())[:14] if d else None, flush=True)
st, d, r = jget("https://stablecoins.llama.fi/stablecoin/1"); print("stablecoin/1 (USDT) history", st, list(d.keys())[:10] if d else None, (len(d["chainBalances"]["Ethereum"]["tokens"]), dt(d["chainBalances"]["Ethereum"]["tokens"][0]["date"])) if d and "chainBalances" in d else None, flush=True)
st, d, r = jget("https://stablecoins.llama.fi/stablecoinprices"); print("stablecoinprices (peg history)", st, len(d or []), dt(d[0]["date"]) if d else None, flush=True)
# price history endpoint (free), and protocols mcap/fdv fields
st, d, r = jget("https://coins.llama.fi/chart/coingecko:bitcoin", {"start": 1514764800, "span": 5, "period": "1d"}); print("coins.llama.fi chart BTC from 2018-01-01", st, str(d)[:200], flush=True)
st, d, r = jget("https://api.llama.fi/protocols"); print("api.llama.fi/protocols", st, len(d or []), sorted(d[0].keys()) if d else None, flush=True)
if d: print("  with mcap:", sum(1 for x in d if x.get("mcap")), "with gecko_id:", sum(1 for x in d if x.get("gecko_id")), "has fdv key:", any("fdv" in x for x in d))
st, d, r = jget("https://api.llama.fi/v2/historicalChainTvl"); print("historicalChainTvl", st, len(d or []), dt(d[0]["date"]) if d else None, flush=True)
st, d, r = jget("https://api.llama.fi/overview/dexs"); print("overview/dexs", st, (list(d.keys())[:8] if d else None), flush=True)
st, d, r = jget("https://pro-api.llama.fi/"); print("pro-api root", st, r.text[:80] if r is not None else None)
