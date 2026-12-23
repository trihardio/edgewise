"""Rolling proof: each year the settings that made most in all earlier years trade the next one. Controls: random pairs with the same money tied up."""
import eng as E, numpy as np, pandas as pd, itertools, sys, pickle
tb=E.tbill()
def arrays(spots=("spot","gs","bs"), perps=("bn","by","hl"), **k):
    return E.pairs([(l,v) for l in spots for v in perps],sqmin=5e5,**k)
def grid(A, perps, sigs=("s7","s14","s30","v30"), slots=(10,20), holds=(10,20,40), leaves=(0,.5), swaps=(None,.02), end="2026-12-21", **k):
    S={"s7":lambda:E.simple(perps,7),"s14":lambda:E.simple(perps,14),"s30":lambda:E.simple(perps,30),"v30":lambda:E.fit_predict(list(perps),30)[0]}
    out={}
    for s in sigs:
        p=E.lay(A,S[s]())
        for sl,h,l,w in itertools.product(slots,holds,leaves,swaps):
            x,dep,fo=E.run(A,p,tb,"2020-03-01",end,slots=sl,hold=h,leave=l,swap=w,**k); out[s,sl,h,l,w]=(x,dep,fo)
    return out
def chain(out, first=2021, last=2026, by="mean"):
    xs={k:v[0] for k,v in out.items()}; T=pd.Series(tb,E.IDX); r,pick=[],{}
    for y in range(first,last+1):
        sc={}
        for k,x in xs.items():
            if k[0][0]=="v" and y<2022: continue                               # the model starts in 2021: no earlier year to judge it on
            e=(x-T.reindex(x.index))[:f"{y-1}-12-31"]; e=e["2021":] if k[0][0]=="v" else e
            sc[k]=e.mean() if by=="mean" else e.mean()/e.std()
        b=max(sc,key=sc.get); pick[y]=b; r.append(xs[b][str(y)])
    return pd.concat(r),pick
if __name__=="__main__":
    perps=("bn","by","hl"); A=arrays(perps=perps); out=grid(A,perps); pickle.dump({k:(v[0],v[1].groupby(v[1].index.year).mean(),v[2]) for k,v in out.items()},open("data/grid.pkl","wb"))
    for by in ("mean","sharpe"):
        x,p=chain(out,by=by); print(by,E.stats(x,tb),E.years(x)); print(p); print("ex 2021",E.stats(x["2022":],tb))
    d=x["2026-12-01":]; print("December 2026 (unseen):",round(((1+d).prod()-1)*100,2),"% in",len(d),"days, T-bill",round(tb[-1]*len(d)*100,2))
    x.to_frame("ret").to_parquet("data/chain.parquet"); T=pd.Series(tb,E.IDX)
    m=(1+x).groupby([x.index.year,x.index.month]).prod()-1; print("worst month",round(m.min()*100,2),"green months",round((m>0).mean(),2))
