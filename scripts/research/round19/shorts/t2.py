from t1 import *
def T_(w,di,kw,fi=weak,k=1.): return run(D,(L.age_own>=w[0])&(L.age_own<=w[1])&fi&L.live&(L.qv>3e5),di,k=k,**kw)
def show(tag,x): s=stat(x,"2021-01-01"); print(f"{tag:34s} cagr {s['cagr']:.1f} sr {s['sr']:.2f} dd {s['dd']:.1f}",years(x["2021":]),flush=True)
if __name__=="__main__":
    T,M=T_((3,45),DI["hh5"],EX["v0"])
    for risk,cap,gr in ((.01,.1,.5),(.01,.1,.75),(.01,.1,1.),(.01,.05,1.),(.01,.03,1.),(.02,.1,1.),(.02,.2,1.),(.005,.1,1.)):
        show(f"r{risk} cap{cap} g{gr}",book(T,M,risk,cap,gr,both,1.5,end="2026-11-30"))
    x=book(T,M,.01,.1,1.,both,1.5,end="2026-11-30"); eq=(1+x).cumprod(); dd=1-eq/eq.cummax()
    s=dd["2021":]; ep=(s<1e-9).cumsum(); e=s.groupby(ep).agg(["max","idxmax","size"]).sort_values("max",ascending=False).head(6); print(e.round(3).to_string()); print("worst days",x["2021":].nsmallest(8).round(3).to_dict())
    m=x["2021":].resample("ME").apply(lambda v:(1+v).prod()-1); print((m*100).round(0).astype(int).groupby(m.index.year).apply(list).to_string())
    print(T.groupby("why").R.agg(["size","mean"])); T["cls"]=T.key.map(dict(zip(D.m.key,D.m.cls))); T["ex"]=T.key.str[:5]; print(T[T.t>"2021"].groupby(["cls","ex"]).R.agg(["size","mean"]))
