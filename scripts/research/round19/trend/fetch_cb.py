"""Fresh coin set: every Coinbase USD coin (delisted included) that never had a Binance USDT spot pair, plus BTC, ETH, LTC. Daily bars."""
import json, sys, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import pandas as pd
HERE = Path(__file__).resolve().parent; OUT = HERE / "data/cb"; OUT.mkdir(exist_ok=True)
def get(u):
    for k in range(6):
        try:
            return json.loads(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "research-client/0.1"}), timeout=20).read())
        except urllib.error.HTTPError as e:
            if e.code == 404: return []
        except Exception: pass
        time.sleep(1 + 2 * k)
    return None
have = {x.split("#")[0][:-4] for x in pd.read_parquet(HERE / "data/spot_close.parquet").columns}
NOT = set("USDT USDC DAI PAX USDP GUSD BUSD PYUSD EURC USDS EURT RAI UST MUSD FDUSD RLUSD USD1 GYEN ZUSD WBTC CBETH CBBTC LSETH WCFG MSOL JITOSOL PAXG XAUT TUSD DEXT_ WAMPL AMPL CGLD_ TBTC USDM USDE SUSDE CBXRP CBDOGE CBADA CBLTC WLUNA".split())
prods = [p for p in get("https://api.exchange.coinbase.com/products") if p["quote_currency"] == "USD"]
todo = [p["base_currency"] for p in prods if (p["base_currency"] not in have and p["base_currency"] not in NOT) or p["base_currency"] in ("BTC", "ETH", "LTC")]
def one(b):
    f = OUT / f"{b}.parquet"
    if f.exists(): return b, -1
    rows, end, miss = [], pd.Timestamp("2026-12-22", tz="UTC"), 0
    while end > pd.Timestamp("2015-01-01", tz="UTC"):
        a = end - pd.Timedelta(days=299)
        r = get(f"https://api.exchange.coinbase.com/products/{b}-USD/candles?granularity=86400&start={a:%Y-%m-%dT00:00:00Z}&end={end:%Y-%m-%dT00:00:00Z}")
        if r is None: return b, None
        rows += r; miss = 0 if r else miss + 1
        if rows and miss >= 2: break                      # listed before this page: done
        end = a - pd.Timedelta(days=1)
    if rows:
        d = pd.DataFrame(rows, columns=["t", "low", "high", "open", "close", "vol"]).drop_duplicates("t").sort_values("t")
        d.index = pd.to_datetime(d.pop("t"), unit="s", utc=True); d.to_parquet(f)
    return b, len(rows)
with ThreadPoolExecutor(4) as ex: res = list(ex.map(one, todo))
print(len(todo), "coins", sum(1 for _, n in res if n), "with bars; failed", [b for b, n in res if n is None]); print("none", [b for b, n in res if n == 0])
