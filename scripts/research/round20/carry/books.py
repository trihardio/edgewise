"""Live check of the cost assumption: what a $7,500 order costs right now in the order books of the coins the rule would hold today."""
import eng as E, numpy as np, pandas as pd, dl, time
V=("bn","by","hl"); p=E.simple(V,14); A=E.pairs([(l,v) for l in ("gs","bs") for v in ("bn",)],sqmin=5e5); s=E.lay(A,p); d=np.flatnonzero(A["ok"].any(1))[-1]
o=[j for j in np.argsort(-np.nan_to_num(s[d],nan=-9)) if A["ok"][d,j]][:24]; print("day",E.IDX[d].date())
def cost(b,a,usd,m=1.0):
    mid=(b[0][0]+a[0][0])/2; r=[]
    for side,sg in ((a,1),(b,-1)):
        left,paid=usd,0
        for px,q in side:
            t=min(left,px*q); paid+=t*sg*(px/mid-1); left-=t
            if left<=0: break
        r.append((paid/usd*1e4) if left<=0 else np.nan)
    return (b[0][0],a[0][0]),r
rows=[]
for j in o:
    c,L=A["coin"][j],A["L"][j]
    if L=="gs":
        z=dl.js(f"https://api.gateio.ws/api/v4/spot/order_book?currency_pair={c}_USDT&limit=100"); bk=[[(float(x),float(y)) for x,y in z[k]] for k in ("bids","asks")] if z else None
    else:
        z=dl.js(f"https://api.bybit.com/v5/market/orderbook?category=spot&symbol={c}USDT&limit=100"); z=(z or {}).get("result") or {}; bk=[[(float(x),float(y)) for x,y in z[k]] for k in ("b","a")] if z.get("b") else None
    f=None
    for n in (c,"1000"+c,"1000000"+c,"1M"+c):
        f=dl.js(f"https://fapi.binance.com/fapi/v1/depth?symbol={n}USDT&limit=100")
        if f: break
    if not bk or not f: print(c,L,"no book"); continue
    _,r1=cost(*bk,7500); (_, _),r2=cost(*[[(float(x),float(y)) for x,y in f[k]] for k in ("bids","asks")],7500)
    rows.append((f"{c}:{L}",round(s[d,j]*1e4,1),*[round(v,1) for v in r1+r2])); time.sleep(.2)
t=pd.DataFrame(rows,columns="pair fund_bps_day spot_buy spot_sell perp_buy perp_sell".split()); print(t.to_string()); print("median bps",t.iloc[:,2:].median().to_dict(),"assumed: spot 20, perp 10; missing =",int(t.isna().sum().sum()))
