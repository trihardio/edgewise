"""Panel 'st': staked ETH (WBETH) and staked SOL (BNSOL) on Binance spot, daily, under the coins ETH and SOL."""
import pandas as pd, dl, panel
r={}
for c,s in (("ETH","WBETHUSDT"),("SOL","BNSOLUSDT")):
    z,t=[],1577836800000
    while True:
        q=dl.js(f"https://data-api.binance.vision/api/v3/klines?symbol={s}&interval=1d&startTime={t}&limit=1000"); z+=q
        if len(q)<1000: break
        t=q[-1][0]+1
    d=pd.DataFrame([[float(v) for v in (x[1],x[2],x[3],x[4],x[7])] for x in z],columns="open high low close quote_volume".split(),index=pd.to_datetime([x[0] for x in z],unit="ms",utc=True)); r[c]=d
panel.put("st",r,{}); print({c:d.quote_volume.groupby(d.index.year).median().round(-4).to_dict() for c,d in r.items()})
