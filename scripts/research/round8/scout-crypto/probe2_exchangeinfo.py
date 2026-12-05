"""Binance fapi exchangeInfo onboardDate + Bybit instruments launchTime. Metadata only."""
import json, urllib.request, collections, datetime as dt
UA={"User-Agent":"edgewise-research-scout/1.0"}
def j(u):
    return json.load(urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=30))
d=j("https://fapi.binance.com/fapi/v1/exchangeInfo")
syms=d["symbols"]
print("binance symbols",len(syms), collections.Counter(s["status"] for s in syms))
print("contractType",collections.Counter(s["contractType"] for s in syms))
print("quote",collections.Counter(s["quoteAsset"] for s in syms).most_common(4))
print("keys",sorted(syms[0].keys())[:40])
perp=[s for s in syms if s["contractType"]=="PERPETUAL" and s["quoteAsset"]=="USDT"]
ob=sorted(s["onboardDate"] for s in perp)
y=collections.Counter(dt.datetime.utcfromtimestamp(x/1000).year for x in ob)
print("USDT perp",len(perp),"earliest",dt.datetime.utcfromtimestamp(ob[0]/1000).date(),dict(sorted(y.items())))
# half-year counts of onboard (events/yr feeding listing rules)
hy=collections.Counter((dt.datetime.utcfromtimestamp(x/1000).year,(dt.datetime.utcfromtimestamp(x/1000).month-1)//6+1) for x in ob)
print("half-year",dict(sorted(hy.items())))
# non-trading
for s in syms:
    if s["status"]!="TRADING": print("nontrading",s["symbol"],s["status"],s["contractType"],dt.datetime.utcfromtimestamp(s["onboardDate"]/1000).date(),dt.datetime.utcfromtimestamp(s["deliveryDate"]/1000).date())
# Bybit
b=[]; cur=""
while True:
    r=j("https://api.bybit.com/v5/market/instruments-info?category=linear&limit=1000"+(f"&cursor={cur}" if cur else ""))["result"]
    b+=r["list"]; cur=r.get("nextPageCursor","")
    if not cur: break
print("bybit linear",len(b),collections.Counter(x["status"] for x in b), collections.Counter(x["contractType"] for x in b))
lt=sorted(int(x["launchTime"]) for x in b if x["contractType"]=="LinearPerpetual" and x["quoteCoin"]=="USDT")
yy=collections.Counter(dt.datetime.utcfromtimestamp(x/1000).year for x in lt)
print("bybit USDT perp",len(lt),"earliest",dt.datetime.utcfromtimestamp(lt[0]/1000).date(),dict(sorted(yy.items())))
print("bybit keys",sorted(b[0].keys()))
json.dump({"binance":[{"symbol":s["symbol"],"onboard":s["onboardDate"],"status":s["status"],"delivery":s["deliveryDate"]} for s in perp],
 "bybit":[{"symbol":x["symbol"],"launch":int(x["launchTime"]),"status":x["status"]} for x in b if x["quoteCoin"]=="USDT"]},
 open("/private/tmp/claude-501/s/262340811227/scratchpad/exinfo.json","w"))
