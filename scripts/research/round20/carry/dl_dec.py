"""December 2026, no earlier round read it: daily bars and funding for every coin liquid in November, added to the panels from 2026-11-27 on."""
import sys, time
import numpy as np, pandas as pd
import dl, panel
D=dl.D; A=pd.Timestamp("2026-11-25",tz="UTC"); a=int(A.timestamp()*1000); b=int(pd.Timestamp("2026-12-23",tz="UTC").timestamp()*1000)
def frame(r,cols,scale=1.0):
    d=pd.DataFrame(r,columns=cols).astype(float); d.index=pd.to_datetime(d.pop("t"),unit="ms",utc=True); d=d[~d.index.duplicated()].sort_index()
    for c in ("open","high","low","close"): d[c]/=scale
    return d
def rate(r,scale=1): return panel.paid(pd.Series([float(x[1]) for x in r],index=pd.to_datetime([int(x[0]) for x in r],unit="ms",utc=True)).sort_index()) if r else None
def names(c): return [(c,1),("1000"+c,1e3),("1000000"+c,1e6),("1M"+c,1e6),("10000"+c,1e4)]
def bn(c):
    for s,m in names(c):
        z=dl.js(f"https://fapi.binance.com/fapi/v1/klines?symbol={s}USDT&interval=1d&startTime={a}&limit=60")
        if z:
            f=dl.js(f"https://fapi.binance.com/fapi/v1/fundingRate?symbol={s}USDT&startTime={a}&limit=1000")
            return frame([[r[0],r[1],r[2],r[3],r[4],r[7]] for r in z],"t open high low close quote_volume".split(),m),rate([(x["fundingTime"],x["fundingRate"]) for x in f])
def by(c):
    for s,m in names(c):
        z=((dl.js(f"https://api.bybit.com/v5/market/kline?category=linear&symbol={s}USDT&interval=D&start={a}&limit=60") or {}).get("result") or {}).get("list")
        if z:
            f,e=[],b
            while True:
                q=dl.js(f"https://api.bybit.com/v5/market/funding/history?category=linear&symbol={s}USDT&startTime={a}&endTime={e}&limit=200")["result"]["list"]; f+=q
                if len(q)<200: break
                e=int(q[-1]["fundingRateTimestamp"])-1
            return frame([[r[0],r[1],r[2],r[3],r[4],r[6]] for r in z],"t open high low close quote_volume".split(),m),rate([(x["fundingRateTimestamp"],x["fundingRate"]) for x in f])
def hl(c):
    import json
    for s,m in ((c,1),("k"+c,1e3)):
        z=dl.js("https://api.hyperliquid.xyz/info",body=dict(type="candleSnapshot",req=dict(coin=s,interval="1d",startTime=a,endTime=b)))
        if z:
            f,t=[],a
            while True:
                q=dl.js("https://api.hyperliquid.xyz/info",body=dict(type="fundingHistory",coin=s,startTime=t,endTime=b)); f+=q or []
                if not q or len(q)<500: break
                t=q[-1]["time"]+1
            return frame([[r["t"],r["o"],r["h"],r["l"],r["c"],float(r["v"])*float(r["c"])] for r in z],"t open high low close quote_volume".split(),m),rate([(x["time"],x["fundingRate"]) for x in f])
def spot(c):
    z=dl.js(f"https://data-api.binance.vision/api/v3/klines?symbol={c}USDT&interval=1d&startTime={a}&limit=60")
    if z: return frame([[r[0],r[1],r[2],r[3],r[4],r[7]] for r in z],"t open high low close quote_volume".split()),None
def main(v):
    P={f:pd.read_parquet(D/f"p_{v}_{f}.parquet").astype("float64") for f in "ohlcq"+("" if v=="spot" else "f")}
    cs=[c for c in P["q"] if c.isascii() and P["q"][c]["2026-11"].median()>=(5e5 if v=="spot" else 2.5e6)]
    print(v,len(cs),flush=True); got={}
    def one(c):
        g=D/f"dec_{v}/{c}.pkl"
        if g.exists(): got[c]=pd.read_pickle(g); return
        r=globals()[v](c)
        if r: g.parent.mkdir(exist_ok=True); pd.to_pickle(r,g); got[c]=r
    dl.pool(one,cs,4)
    i=panel.IDX[panel.IDX>=pd.Timestamp("2026-11-28",tz="UTC")]; chk=[]
    for c,(k,f) in got.items():
        old=P["o"][c]["2026-11-25":"2026-11-27"]; chk.append(float((k.open.reindex(old.index)/old-1).abs().max()))
        for x,n in zip("ohlcq",("open","high","low","close","quote_volume")): P[x].loc[i,c]=k[n].reindex(i).to_numpy()
        if f is not None: P["f"].loc[i,c]=f.reindex(i).to_numpy()
    for x,d in P.items(): d.to_parquet(D/f"p_{v}_{x}.parquet")
    print(v,"filled",len(got),"overlap price error max",np.nanmax(chk),"median",np.nanmedian(chk),flush=True)
for v in sys.argv[1:]: main(v)
