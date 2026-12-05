import urllib.request, urllib.error, json, datetime as dt, re
UA={"User-Agent":"edgewise-research-scout/1.0"}
def ts(s): return int(dt.datetime.fromisoformat(s).replace(tzinfo=dt.timezone.utc).timestamp()*1000)
def d(m): return dt.datetime.fromtimestamp(m/1000,dt.timezone.utc).date()
def get(u,data=None):
    req=urllib.request.Request(u,data=data,headers={**UA,**({"Content-Type":"application/json"} if data else {})})
    try: return json.load(urllib.request.urlopen(req,timeout=30))
    except urllib.error.HTTPError as e: return {"ERR":e.code,"body":e.read()[:150].decode("utf8","replace")}
    except Exception as e: return {"ERR":str(e)[:100]}
# Binance funding history first rows
r=get(f"https://fapi.binance.com/fapi/v1/fundingRate?symbol=BTCUSDT&startTime={ts('2019-09-01')}&endTime={ts('2019-12-31')}&limit=1000")
print("binance fundingRate BTC 2019Q4 rows",len(r), r[0] if r else None)
r=get(f"https://fapi.binance.com/fapi/v1/fundingRate?symbol=BTCUSDT&startTime={ts('2020-01-01')}&endTime={ts('2024-06-30')}&limit=1000"); print("binance page rows",len(r), "last",d(r[-1]["fundingTime"]))
fi=get("https://fapi.binance.com/fapi/v1/fundingInfo"); print("binance fundingInfo rows",len(fi) if isinstance(fi,list) else fi, fi[0] if isinstance(fi,list) else "")
# Bybit funding
r=get(f"https://api.bybit.com/v5/market/funding/history?category=linear&symbol=BTCUSDT&startTime={ts('2020-01-01')}&endTime={ts('2020-03-01')}&limit=200")
l=r.get("result",{}).get("list",[]) if "result" in r else r; print("bybit funding rows",len(l), l[-1] if l else l)
# Bybit kline daily depth
r=get(f"https://api.bybit.com/v5/market/kline?category=linear&symbol=BTCUSDT&interval=D&start={ts('2019-01-01')}&end={ts('2020-06-01')}&limit=1000")
l=r.get("result",{}).get("list",[]) if "result" in r else r; print("bybit BTC D kline rows",len(l),"earliest",d(int(l[-1][0])) if l else None)
r=get(f"https://api.bybit.com/v5/market/open-interest?category=linear&symbol=BTCUSDT&intervalTime=1h&startTime={ts('2020-01-01')}&endTime={ts('2020-03-01')}&limit=200")
l=r.get("result",{}).get("list",[]) if "result" in r else r; print("bybit OI rows 2020",len(l), "(0 => no deep history)" )
r=get(f"https://api.bybit.com/v5/market/open-interest?category=linear&symbol=BTCUSDT&intervalTime=1d&startTime={ts('2022-01-01')}&endTime={ts('2022-03-01')}&limit=200")
l=r.get("result",{}).get("list",[]) if "result" in r else r; print("bybit OI 1d rows 2022Q1",len(l), l[-1] if l else r)
r=get(f"https://api.bybit.com/v5/market/account-ratio?category=linear&symbol=BTCUSDT&period=1d&startTime={ts('2022-01-01')}&endTime={ts('2022-03-01')}&limit=50")
print("bybit account-ratio 2022Q1", r if "ERR" in r else len(r["result"]["list"]))
# Binance OI hist (2022)
r=get(f"https://fapi.binance.com/futures/data/openInterestHist?symbol=BTCUSDT&period=1d&startTime={ts('2022-01-01')}&endTime={ts('2022-03-01')}&limit=500"); print("binance openInterestHist 2022Q1", r if isinstance(r,dict) else len(r))
# Hyperliquid
r=get("https://api.hyperliquid.xyz/info",json.dumps({"type":"fundingHistory","coin":"BTC","startTime":ts("2023-06-01"),"endTime":ts("2023-08-01")}).encode())
print("hyperliquid fundingHistory rows", len(r) if isinstance(r,list) else r, r[0] if isinstance(r,list) and r else "")
# OKX funding history
r=get("https://www.okx.com/api/v5/public/funding-rate-history?instId=BTC-USDT-SWAP&limit=100&before=1&after=%d"%ts('2022-01-01')); print("okx funding hist 2022", r if "ERR" in r else (r.get("code"),len(r.get("data",[]))))
# public.bybit.com index
t=urllib.request.urlopen(urllib.request.Request("https://public.bybit.com/",headers=UA),timeout=30).read().decode()
print("public.bybit.com links",re.findall(r'href="([^"]+/)"',t)[:20])
