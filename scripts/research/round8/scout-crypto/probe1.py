"""Probe free endpoints: status, size, first keys. Scout only; no price/return analysis."""
import json, sys, time, urllib.request, urllib.error
UA = {"User-Agent": "edgewise-research-scout/1.0"}
def get(url, timeout=25):
    req = urllib.request.Request(url, headers=UA)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            b = r.read(); return r.status, b, dict(r.headers)
    except urllib.error.HTTPError as e:
        return e.code, e.read()[:300], {}
    except Exception as e:
        return -1, str(e).encode()[:300], {}
tests = {
 "binance_fapi_exchangeInfo": "https://fapi.binance.com/fapi/v1/exchangeInfo",
 "bybit_instruments": "https://api.bybit.com/v5/market/instruments-info?category=linear&limit=1000",
 "defillama_emissions": "https://api.llama.fi/emissions",
 "defillama_emission_arb": "https://api.llama.fi/emission/arbitrum",
 "deribit_dvol": "https://www.deribit.com/api/v2/public/get_volatility_index_data?currency=BTC&start_timestamp=1577836800000&end_timestamp=1580515200000&resolution=86400",
 "coinmetrics_catalog": "https://community-api.coinmetrics.io/v4/catalog/metrics",
 "farside_btc": "https://farside.co.uk/bitcoin-etf-flow-all-data/",
 "coingecko_ping": "https://api.coingecko.com/api/v3/ping",
 "cryptorank_unlocks": "https://api.cryptorank.io/v0/token-unlock/all",
 "tokenomist": "https://tokenomist.ai/",
 "hyperliquid_meta": None,
}
out = {}
for k, u in tests.items():
    if not u: continue
    s, b, h = get(u)
    out[k] = (s, len(b), b[:160].decode("utf8", "replace").replace("\n", " "))
    print(k, s, len(b), out[k][2][:110])
    time.sleep(0.5)
