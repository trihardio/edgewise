"""The other side: perps whose shorts pay. Long the perp, short the borrowed coin. Borrow cost = OKX's public lending rate / 0.85 (15% goes to its insurance fund). One 100-hour page every 8 days from 2024-06."""
import sys, numpy as np, pandas as pd, dl, eng as E
D=dl.D
f=E.P("bn","f"); q=E.P("bn","q").rolling(30,min_periods=15).median().shift(1)>=5e6; m14=np.maximum(f.rolling(14,min_periods=11).mean(),f.rolling(3).mean()).shift(1)
n=((m14<-8e-4)&q)["2024-06":].sum().sort_values(ascending=False); okx={x.stem for x in (D/"okx_fund").glob("*.parquet")}
L=[c for c in n.index if n[c]>=40 and c in okx and c in E.P("spot","o")]; print("coins with 40+ paying days",int((n>=40).sum()),"on OKX and Binance spot",len(L),L[:20],flush=True)
def one(c):
    g=D/f"borrow/{c}.parquet"
    if g.exists(): return
    g.parent.mkdir(exist_ok=True); w=m14.index[(m14[c]<-5e-4)&(m14.index>="2024-06")]; r=[]
    pts=sorted({pd.Timestamp("2024-06-01",tz="UTC")+pd.Timedelta(days=8*int((d-pd.Timestamp("2024-06-01",tz="UTC")).days//8)+8) for d in w})
    for t in pts:
        z=dl.js(f"https://www.okx.com/api/v5/finance/savings/lending-rate-history?ccy={c}&limit=100&after={int(t.timestamp()*1000)}")
        if z is None: break
        r+=[(int(x["ts"]),float(x["lendingRate"])) for x in z["data"]]
    if not r: return f"{c} not lent"
    s=pd.DataFrame(r,columns=["t","lend"]).drop_duplicates("t"); s.index=pd.to_datetime(s.pop("t"),unit="ms",utc=True); s.sort_index().to_parquet(g); return f"{c} {len(pts)} pages, lending %/yr {s.lend.mean()*100:.0f}, funding on those days %/yr {f[c][w].mean()*36500:.0f}"
dl.pool(one,L[:int(sys.argv[1])],4)
