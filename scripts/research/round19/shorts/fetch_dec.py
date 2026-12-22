"""December 2026: 1h bars and funding from 2026-08-01 to 2026-12-21 for every coin whose first Binance/Bybit perp bar is on or after 2026-08-01."""
import json,time,urllib.request
from base import *
O=HERE/"data/dec"; A0=int(pd.Timestamp("2026-08-01",tz="UTC").timestamp()*1000); Z=int(pd.Timestamp("2026-12-22",tz="UTC").timestamp()*1000)-1
def get(u):
    for i in range(5):
        try:
            with urllib.request.urlopen(u,timeout=30) as r: return json.load(r)
        except Exception as e: err=e; time.sleep(3*(i+1))
    raise err
ei=get("https://fapi.binance.com/fapi/v1/exchangeInfo")["symbols"]
bn=[(x["symbol"],x["onboardDate"]) for x in ei if x["quoteAsset"]=="USDT" and x["contractType"]=="PERPETUAL" and x["underlyingType"]=="COIN" and x["onboardDate"]>=A0]
import collections; print("binance new",len(bn),collections.Counter(x["underlyingType"] for x in ei if x["onboardDate"]>=A0))
by=[];cur=""
while True:
    d=get(f"https://api.bybit.com/v5/market/instruments-info?category=linear&limit=1000&cursor={cur}")["result"]; by+=d["list"]; cur=d.get("nextPageCursor")
    if not cur: break
json.dump(by,open(O/"bybit_inst.json","w")); print(collections.Counter(x.get("symbolType") for x in by if int(x["launchTime"])>=A0), [ (x["symbol"],x.get("symbolType")) for x in by if int(x["launchTime"])>=A0][:5])
yb=[(x["symbol"],int(x["launchTime"])) for x in by if int(x["launchTime"])>=A0 and x["settleCoin"]=="USDT" and x["contractType"]=="LinearPerpetual"]
pd.DataFrame([("binance",*x) for x in bn]+[("bybit",*x) for x in yb],columns=["ex","sym","t0"]).to_csv(O/"new.csv",index=False)
