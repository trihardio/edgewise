"""Live and dead contract lists of Gate, KuCoin and MEXC perps and Gate/KuCoin/MEXC spot. Saves raw json, prints counts."""
import json, time, urllib.request
from pathlib import Path
D = Path(__file__).resolve().parent / "data/lists"; D.mkdir(parents=True, exist_ok=True)
U = {"gate_perp": "https://api.gateio.ws/api/v4/futures/usdt/contracts", "gate_tick": "https://api.gateio.ws/api/v4/futures/usdt/tickers", "gate_delisted": "https://api.gateio.ws/api/v4/futures/usdt/contracts?status=delisted",
     "gate_spot": "https://api.gateio.ws/api/v4/spot/tickers", "mexc_perp": "https://contract.mexc.com/api/v1/contract/detail", "mexc_tick": "https://contract.mexc.com/api/v1/contract/ticker",
     "kc_perp": "https://api-futures.kucoin.com/api/v1/contracts/active", "kc_spot": "https://api.kucoin.com/api/v1/market/allTickers", "mexc_spot": "https://api.mexc.com/api/v3/ticker/24hr",
     "okx": "https://www.okx.com/api/v5/public/instruments?instType=SWAP"}
for k, u in U.items():
    try:
        b = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "paper-research-reader"}), timeout=60).read()
        j = json.loads(b); (D / f"{k}.json").write_bytes(b)
        d = j if isinstance(j, list) else j["data"]; d = d.get("ticker", d) if isinstance(d, dict) else d
        print(k, len(b) // 1000, "kB", len(d), str(d[0])[:330])
    except Exception as e: print(k, "FAILED", str(e)[:200])
    time.sleep(.5)
