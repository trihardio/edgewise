"""Real trades behind a random sample of my crash exits: price got when both legs trade at market `w` seconds after the minute closes,
filling the account's size against trades on the taker's own side, compared with the model fill (minute mean) before the 0.35% haircut. Usage: ticks.py <mode> <n>  (takes the next n in a fixed random order, skips done)"""
import io, sys, urllib.request, zipfile, numpy as np, pandas as pd, bt
from concurrent.futures import ThreadPoolExecutor
mode,n=sys.argv[1],int(sys.argv[2]); sp=dict(pd.read_csv(bt.H/f"cache/{mode}_syms.csv").to_numpy())
tr=pd.read_csv(bt.H/f"cache/{mode}_base_trades.csv",parse_dates=["t","out"]); f=bt.H/f"cache/{mode}_ticks.csv"; fl=bt.H/f"cache/{mode}_ticks_tried.csv"
done=set(map(tuple,pd.read_csv(fl).astype(str).to_numpy())) if fl.exists() else set()
tr=tr[tr.why=="crash"].sample(frac=1,random_state=1); tr=tr[[(a,str(b)) not in done for a,b in zip(tr.sym,tr.out)]].head(n)
def day(kind,s,d,T):
    u=f"https://data.binance.vision/data/{kind}/daily/aggTrades/{s}/{s}-aggTrades-{d}.zip"
    q=urllib.request.Request(u,method="HEAD")
    if int(urllib.request.urlopen(q,timeout=20).headers["Content-Length"])>80e6: return "big"
    z=zipfile.ZipFile(io.BytesIO(urllib.request.urlopen(u,timeout=90).read())); keep=[]
    for c in pd.read_csv(z.open(z.namelist()[0]),header=None,usecols=[1,2,5,6],names=["p","q","t","m"],dtype=str,chunksize=400000):
        c=c[c.t.str.isdigit()]; t=c.t.astype("int64"); t=t.where(t<1e14,t//1000)
        k=(t>=T-1000)&(t<T+400000)
        if k.any(): keep.append(pd.DataFrame(dict(t=t[k],p=c.p[k].astype(float),q=c.q[k].astype(float),m=c.m[k].str.lower().eq("true"))))
    return pd.concat(keep) if keep else "none"
def fill(x,T,usd,sell,m):
    x=x[(x.t>=T)&(x.m==sell)]; v=(x.p*x.q).cumsum(); 
    if not len(x) or v.iloc[-1]<usd: return np.nan
    x=x.iloc[:int((v<usd).sum())+1]; w=(x.p*x.q); w.iloc[-1]-=v.iloc[len(x)-1]-usd
    return w.sum()/(w/x.p).sum()*m
def one(r):
    m=1.0 if sp[r.sym]==r.sym else 1e6 if r.sym.startswith(("1000000","1M")) else 1e3
    T=int(r.out.timestamp()*1000)
    try: a=day("spot",sp[r.sym],f"{r.out:%Y-%m-%d}",T); b=day("futures/um",r.sym,f"{r.out:%Y-%m-%d}",T)
    except Exception as e: return (r.sym,r.out,str(e)[:20])
    if isinstance(a,str) or isinstance(b,str): return (r.sym,r.out,"skip")
    return (r.sym,r.out,"ok",r.g_out,*[fill(b,T+w*1000,u,False,1.0)/fill(a,T+w*1000,u,True,m)-1 for w,u in ((2,250),(2,2500),(10,2500),(30,2500),(60,2500),(300,2500))])
with ThreadPoolExecutor(4) as ex: R=list(ex.map(one,tr.itertuples()))
o=pd.DataFrame([x for x in R if x[2]=="ok"],columns="sym out ok model s2_250 s2 s10 s30 s60 s300".split()); o.to_csv(f,mode="a",header=not f.exists(),index=False); print(pd.Series([x[2] for x in R]).value_counts().to_dict()); print(o.iloc[:,3:].mean().mul(100).round(2).to_dict())
pd.DataFrame([(x[0],str(x[1])) for x in R if x[2] in ("ok","skip")],columns=["sym","out"]).to_csv(fl,mode="a",header=not fl.exists(),index=False)
