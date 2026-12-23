"""Order-book snapshot of every spot market the rule may use and of the perps: cost in bps of a $1k, $2k, $4k and $7.5k market order. Appends to data/books.parquet."""
import eng as E, numpy as np, pandas as pd, dl, time
SZ=(1000,2000,4000,7500); D=dl.D; now=pd.Timestamp.now(tz="UTC").floor("min"); day=pd.Timestamp("2026-11-29",tz="UTC"); rows=[]
def cost(side,sg,mid):
    r=[]
    for usd in SZ:
        left,paid=usd,0
        for px,q in side:
            t=min(left,px*q); paid+=t*sg*(px/mid-1); left-=t
            if left<=0: break
        r.append(paid/usd*1e4 if left<=0 else np.nan)
    return r
def one(k):
    v,c=k; z=None
    if v=="gs": z=dl.js(f"https://api.gateio.ws/api/v4/spot/order_book?currency_pair={c}_USDT&limit=100"); bk=z and (z["bids"],z["asks"])
    elif v=="bs": z=((dl.js(f"https://api.bybit.com/v5/market/orderbook?category=spot&symbol={c}USDT&limit=200") or {}).get("result") or {}); bk=z.get("b") and (z["b"],z["a"])
    elif v=="spot": z=dl.js(f"https://data-api.binance.vision/api/v3/depth?symbol={c}USDT&limit=100"); bk=z and (z["bids"],z["asks"])
    else:
        for n in (c,"1000"+c,"1000000"+c,"1M"+c):
            z=dl.js(f"https://fapi.binance.com/fapi/v1/depth?symbol={n}USDT&limit=100")
            if z: break
        bk=z and (z["bids"],z["asks"])
    if not bk or not bk[0] or not bk[1]: return
    b,a=[[(float(x),float(y)) for x,y,*_ in s] for s in bk]; mid=(b[0][0]+a[0][0])/2
    rows.append((now,v,c,(a[0][0]/b[0][0]-1)*1e4,*cost(a,1,mid),*cost(b,-1,mid)))
L=[]
for v,m in (("gs",3e5),("bs",3e5),("spot",1e6),("bn",5e6)):
    q=E.P(v,"q").rolling(30,min_periods=15).median().loc[day]; cs=[c for c in q.index if q[c]>=m]
    if v in("gs","bs"): cs=[c for c in cs if c in E.P("bn","q") or c in E.P("by","q")]
    if v=="spot": cs=cs[::3]
    if v=="bn": cs=[c for c in cs if c in E.P("gs","q") or c in E.P("bs","q") or hash(c)%4==0]
    L+=[(v,c) for c in cs]
print(len(L),flush=True); dl.pool(one,L,4)
t=pd.DataFrame(rows,columns=["t","v","c","spread"]+[f"b{s}" for s in SZ]+[f"s{s}" for s in SZ]); f=D/"books.parquet"
if f.exists(): t=pd.concat([pd.read_parquet(f),t])
t.to_parquet(f)
for s in SZ: t[f"m{s}"]=(t[f"b{s}"]+t[f"s{s}"])/2
t["vol"]=[E.P(v,"q")[c].rolling(30,min_periods=15).median().loc[day] for v,c in zip(t.v,t.c)]
t["vb"]=pd.cut(t.vol,[0,5e5,1e6,2e6,5e6,2e7,1e12],labels=["<.5M","<1M","<2M","<5M","<20M",">20M"])
print(t.groupby(["v","vb"],observed=True)[["spread"]+[f"m{s}" for s in SZ]].median().round(0).assign(n=t.groupby(["v","vb"],observed=True).size(),p75=t.groupby(["v","vb"],observed=True).m2000.quantile(.75).round(0)).to_string())
