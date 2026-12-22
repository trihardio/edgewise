"""Listing short: walk-forward picks (out/wf.pkl), re-simulated under stress, plus luck checks. Writes returns_listing_short.csv"""
from wf import *; import wfr
res=pd.read_pickle(HERE/"out/wf.pkl"); x1,pk=wfr.wf(res); END="2026-11-30"
def chain(hedge=H.mix,hk=1.5,risk=.01,cap=.1,gr=1.,order=0,mask=None,**kw):
    c={};out=[];TT=[]
    for Y,g in pk:
        if g not in c: T,M=trades(*g,**kw); c[g]=(T,book(T,M,risk,cap,gr,hedge,hk*kw.get("k",1),end=END,order=order))
        out.append(c[g][1][str(Y)]); TT.append(c[g][0][c[g][0].t.dt.year==Y])
    return pd.concat(out),pd.concat(TT)
def p(n,x,T=None): s=stat(x); print(f"{n:34s} cagr {s['cagr']:.1f} sr {s['sr']:.2f} dd {s['dd']:.1f}",years(x),"" if T is None else f"n {len(T)} R {T.R.mean():.3f} win {(T.R>0).mean()*100:.0f}",flush=True)
if __name__=="__main__":
    x,T=chain(); p("walk-forward",x,T); assert abs(x-x1).max()<1e-5
    x.rename("ret").rename_axis("date").round(8).to_csv(HERE/"returns_listing_short.csv"); T.to_csv(HERE/"out/trades_listing_wf.csv",index=False)
    p("no hedge",*chain(None)); p("BTC hedge",*chain(H.btc,1)); p("alt hedge",*chain(H.alt,2)); p("2x costs",*chain(k=2.)); p("stops slip +1%",*chain(xstop=100)); p("stops slip +3%",*chain(xstop=300)); p("enter 1h late",*chain(late=1)); p("enter 6h late",*chain(late=6))
    p("2x costs + 1% stops",*chain(k=2.,xstop=100)); p("half size",*chain(risk=.005)); p("double size",*chain(risk=.02,gr=2.,cap=.2)); 
    print("order of same-day entries",[round(stat(chain(order=i)[0])["cagr"],1) for i in range(1,6)])
    y=x.groupby(x.index.year).apply(lambda v:(1+v).prod()-1); b=y.idxmax(); p("without best year %d"%b,x[x.index.year!=b]); 
    c=T.groupby("key").pnl.sum().sort_values(); print("coins",len(c),"R without best 10 coins",round(T[~T.key.isin(T.groupby('key').R.sum().nlargest(10).index)].R.mean(),3)); d=T.groupby("t").R.sum(); print("day-clustered t %.2f"%(T.groupby("t").R.mean().mean()/T.groupby("t").R.mean().std()*T.t.nunique()**.5), "by venue",T.groupby(T.key.str.split(":").str[0]).R.agg(["size","mean"]).round(3).T.to_dict())
    btc=H.btc["2022-01-01":END]; v=btc*(x.std()/btc.std()); p("BTC held at the same volatility",v)
    q=-H.alt["2022-01-01":END]; p("short alts, same vol",q*(x.std()/q.std()))
