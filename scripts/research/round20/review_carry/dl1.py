"""December 2026 daily bars and funding for perps the lab did not fetch after 30 November, and hourly bars around real delistings."""
import sys, json, time; sys.path.insert(0,"scripts/research/round20/review_carry")
from web import js
import pandas as pd
O="scripts/research/round20/review_carry/data/"
ms=lambda s:int(pd.Timestamp(s,tz="UTC").timestamp()*1000)
t=pd.read_pickle(O+"dead.pkl"); t["d"]=t.d.astype(str)
dec=t[t.d=="2026-12-01"][["coin","p"]].drop_duplicates()
out={}
for c,p in dec.itertuples(index=False):
    if p=="bn":
        k=js(f"https://fapi.binance.com/fapi/v1/klines?symbol={c}USDT&interval=1d&startTime={ms('2026-11-28')}&limit=30"); f=js(f"https://fapi.binance.com/fapi/v1/fundingRate?symbol={c}USDT&startTime={ms('2026-11-28')}&limit=1000")
    elif p=="by":
        k=js(f"https://api.bybit.com/v5/market/kline?category=linear&symbol={c}USDT&interval=D&start={ms('2026-11-28')}&limit=30"); f=[]; e=ms('2026-12-23')
        for _ in range(4):
            z=js(f"https://api.bybit.com/v5/market/funding/history?category=linear&symbol={c}USDT&startTime={ms('2026-11-28')}&endTime={e}&limit=200")
            L=z["result"]["list"] if isinstance(z,dict) else []; f+=L
            if len(L)<200: break
            e=int(L[-1]["fundingRateTimestamp"])-1
    else: continue
    out[c,p]=(k,f); print(c,p,len(k) if isinstance(k,list) else (len(k["result"]["list"]) if isinstance(k,dict) else k),len(f) if isinstance(f,list) else f,flush=True)
pd.to_pickle(out,O+"dec_raw.pkl")
