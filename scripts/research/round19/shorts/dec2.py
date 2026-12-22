"""Fetch 1h bars + funding to 2026-12-21 for a list of (exchange, symbol, start) -> pack h1_dec."""
import json,time,urllib.request,urllib.parse,sys
from base import *
O=HERE/"data/dec"; Z=int(pd.Timestamp("2026-12-22",tz="UTC").timestamp()*1000)
def get(u):
    for i in range(5):
        try:
            with urllib.request.urlopen(u,timeout=30) as r: return json.load(r)
        except Exception as e: err=e; time.sleep(3*(i+1))
    raise err
def fetch(ex,s,a,z=Z):
    a=a//3600000*3600000; B=[];F=[]; q=urllib.parse.quote(s)
    if ex=="binance":
        for i in range(a,z,1000*3600000): B+=[(x[0],x[1],x[2],x[3],x[4],x[7]) for x in get(f"https://fapi.binance.com/fapi/v1/klines?symbol={q}&interval=1h&startTime={i}&endTime={min(i+1000*3600000,z)-1}&limit=1000")]; time.sleep(.25)
        i=a
        while i<z:
            d=get(f"https://fapi.binance.com/fapi/v1/fundingRate?symbol={q}&startTime={i}&endTime={z}&limit=1000"); F+=[(x["fundingTime"],x["fundingRate"]) for x in d]; time.sleep(.6)
            if len(d)<1000: break
            i=d[-1]["fundingTime"]+1
    else:
        for i in range(a,z,1000*3600000): B+=[(x[0],x[1],x[2],x[3],x[4],x[6]) for x in get(f"https://api.bybit.com/v5/market/kline?category=linear&symbol={s}&interval=60&start={i}&end={min(i+999*3600000,z-1)}&limit=1000")["result"]["list"]]; time.sleep(.1)
        for i in range(a,z,8*86400000): F+=[(x["fundingRateTimestamp"],x["fundingRate"]) for x in get(f"https://api.bybit.com/v5/market/funding/history?category=linear&symbol={s}&startTime={i}&endTime={min(i+8*86400000-1,z-1)}&limit=200")["result"]["list"]]; time.sleep(.08)
    if len(B)<48: return None
    d=pd.DataFrame(B,columns="t open high low close qv".split()).astype(float).drop_duplicates("t").sort_values("t"); d["hr"]=(d.t//3600000).astype(int)
    f=pd.DataFrame(F,columns=["t","r"]).astype(float); f["hr"]=(f.t/3600000).round().astype(int); d["fund"]=d.hr.map(f.groupby("hr").r.sum()).fillna(0)
    d=d[(d.qv>0).cumsum()>0]; return d[["hr","open","high","low","close","qv","fund"]].to_numpy(float).copy(order="C")
def pack(items,name):
    arr=[];meta=[];n=0
    for ex,s,a in items:
        x=fetch(ex,s,a)
        if x is None: print("none",ex,s); continue
        arr.append(x); meta.append((f"{ex}:{s}",n,n+len(x),"",lib.coin_class(s),1)); n+=len(x)
    np.save(HERE/f"data/h1_{name}.npy",np.concatenate(arr)); pd.DataFrame(meta,columns="key i0 i1 born cls fund".split()).to_csv(HERE/f"data/h1_{name}_meta.csv",index=False); print(name,len(meta))
if __name__=="__main__":
    n=pd.read_csv(O/"new.csv"); by={x["symbol"]:x for x in json.load(open(O/"bybit_inst.json"))}
    n=n[[r.ex=="binance" or by[r.sym].get("symbolType") in ("","innovation") for r in n.itertuples()]].sort_values("t0"); bn=dict(zip(n[n.ex=="binance"].sym,n[n.ex=="binance"].t0))
    n=n[[r.ex=="binance" or r.sym not in bn or r.t0<bn[r.sym]-2*86400000 for r in n.itertuples()]]; n=n[~n.sym.isin(["FETUSDT"])]    # FET is a relisted old coin
    pack([(r.ex,r.sym,r.t0) for r in n.itertuples()],"dec")
    # hedge returns for December
    h={s:fetch("binance",s,int(pd.Timestamp("2026-11-25",tz="UTC").timestamp()*1000)) for s in ("BTCUSDT",)}; np.save(HERE/"data/btc_dec.npy",h["BTCUSDT"])
