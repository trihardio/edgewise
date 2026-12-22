"""1h bars + funding for the first 150 days of coins listed first (7+ days) or only on MEXC, Gate or KuCoin. Public endpoints, slow pace."""
import json,time,urllib.error,urllib.request,concurrent.futures as cf
from base import *
V=HERE/"data/v"; t=pd.read_csv(V/"plan.csv",parse_dates=["t0"])
kc={x["symbol"] for x in json.load(open(V/"kucoin.json"))["data"] if x.get("assetClass")=="CRYPTO"}
t=t[(t.venue.isin(["mexc","gate"]))|((t.venue=="kucoin")&t.sym.isin(kc))]
t=t[(t.excl|(t.lead>=7))&(t.t0<"2026-11-25")&~t.b.isin(["USDC","PAXG","XAUT","BTC","ETH"])].sort_values("t0").drop_duplicates("b")
print(len(t),t.venue.value_counts().to_dict(),t.excl.sum())
def get(u):
    for i in range(5):
        try:
            with urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":"research-script"}),timeout=30) as r: j=json.load(r)
            if isinstance(j,dict) and j.get('success') is False: raise OSError(j.get('message'))
            return j
        except urllib.error.HTTPError as e:
            if e.code!=429: raise
            err=e; time.sleep(5*(i+1))
        except Exception as e:
            err=e; time.sleep(2*(i+1))
    raise err
def one(r):
    p=V/f"{r.venue}_{r.b}.parquet"
    if p.exists(): return "have"
    a=int(r.t0.timestamp())-86400; z=min(a+152*86400,1797897600); B=[];F=[]
    if r.venue=="mexc":
        for s in range(a,z,1900*3600):
            d=get(f"https://contract.mexc.com/api/v1/contract/kline/{r.sym}?interval=Min60&start={s}&end={min(s+1900*3600-3600,z)}").get("data") or {}
            B+=list(zip(d.get("time",[]),d["open"],d["high"],d["low"],d["close"],d["amount"])) if d.get("time") else []; time.sleep(.15)
        pg=1
        while True:
            d=get(f"https://contract.mexc.com/api/v1/contract/funding_rate/history?symbol={r.sym}&page_num={pg}&page_size=1000")["data"]
            F+=[(x["settleTime"]/1000,x["fundingRate"]) for x in d["resultList"]]
            if pg>=d["totalPage"] or not d["resultList"] or F[-1][0]<a: break
            pg+=1; time.sleep(.15)
    elif r.venue=="gate":
        for s in range(a,z,1900*3600):
            try: d=get(f"https://api.gateio.ws/api/v4/futures/usdt/candlesticks?contract={r.sym}&interval=4h&from={s}&to={min(s+1900*3600-3600,z)}")
            except Exception: d=[]
            B+=[(x["t"],float(x["o"]),float(x["h"]),float(x["l"]),float(x["c"]),float(x["sum"])) for x in d]; time.sleep(.15)
        for s in range(a,z,40*86400):
            try: d=get(f"https://api.gateio.ws/api/v4/futures/usdt/funding_rate?contract={r.sym}&from={s}&to={min(s+40*86400,z)}&limit=1000")
            except Exception: d=[]
            F+=[(x["t"],float(x["r"])) for x in d]; time.sleep(.15)
    else:
        for s in range(a,z,190*3600):
            d=get(f"https://api-futures.kucoin.com/api/v1/kline/query?symbol={r.sym}&granularity=60&from={s*1000}&to={min(s+190*3600-3600,z)*1000}").get("data") or []
            B+=[(x[0]/1000,x[1],x[2],x[3],x[4],x[6] if len(x)>6 else x[5]) for x in d]; time.sleep(.2)
        for s in range(a,z,30*86400):
            d=get(f"https://api-futures.kucoin.com/api/v1/contract/funding-rates?symbol={r.sym}&from={s*1000}&to={min(s+30*86400,z)*1000}").get("data") or []
            F+=[(x["timepoint"]/1000,x["fundingRate"]) for x in d]; time.sleep(.2)
    if r.venue=="gate":   # a 4h bar becomes one full 1h row and three flat ones
        B=[(y[0]+3600*j,)+(y[1:] if j==0 else (y[4],)*4+(0.,)) for y in B for j in range(4)]
    if len(B)<72: return f"short {r.venue} {r.b} {len(B)}"
    b=pd.DataFrame(B,columns="t open high low close qv".split()).astype(float).drop_duplicates("t").sort_values("t"); b["hr"]=(b.t//3600).astype(int)
    f=pd.DataFrame(F,columns=["t","r"]).astype(float); f["hr"]=(f.t/3600).round().astype(int); b["fund"]=b.hr.map(f.groupby("hr").r.sum()).fillna(0)
    b["nf"]=len(f); b.drop(columns="t").to_parquet(p); return "ok"
def safe(r):
    try: return one(r)
    except Exception as e: return f'err {r.venue} {r.b} {e!r}'[:150]
with cf.ThreadPoolExecutor(3) as ex:
    res=list(ex.map(safe,t.itertuples()))
t.to_csv(V/"fetched.csv",index=False); import collections; print(collections.Counter(x.split()[0] for x in res)); print([x for x in res if x.startswith(("short","err"))][:20])
