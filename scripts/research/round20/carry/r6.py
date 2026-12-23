"""Rules side by side in the margin-aware engine: simple means, venue ridge, pair ridge, with the gap added or not."""
import eng as E, numpy as np, pandas as pd, sys
tb=E.tbill(); V=["bn","by","hl"]
def lay(A,p):
    """venue panel -> day x pair: short leg's number less the long leg's."""
    o=np.empty(A["gain"].shape,np.float32)
    for j,(c,L,S) in enumerate(zip(A["coin"],A["L"],A["S"])):
        o[:,j]=p[S][c].to_numpy()-(0 if L=="spot" else p[L][c].to_numpy())
    return o
def show(tag,A,p,**k):
    x,dep,fo=E.run(A,p,tb,"2021-01-01","2026-11-27",**k)
    x2=E.run(A,p,tb,"2021-01-01","2026-11-27",**{**k,"k":2})[0]; xl=E.run(A,p,tb,"2021-01-01","2026-11-27",**{**k,"lag":1})[0]
    print(tag,k,list(E.stats(x,tb).values()),list(E.years(x).values()),"dep",round(dep.mean(),2),"f",fo,"2x",E.stats(x2,tb)["xs"],"lag",E.stats(xl,tb)["xs"],flush=True)
if __name__=="__main__":
    S={"s7":E.simple(V,7),"s14":E.simple(V,14),"s3":E.simple(V,3),"v30":E.fit_predict(V,30)[0],"v14":E.fit_predict(V,14)[0]}
    A=E.pairs([("spot",v) for v in V])
    for n,p in S.items():
        q=lay(A,p)
        for sl,h in ((20,30),(20,20),(10,20)): show("spot "+n,A,q,slots=sl,hold=h)
    q=lay(A,S["s7"])
    show("spot s7+gap",A,q+np.nan_to_num(A["gap"])/30,slots=20,hold=30)
    show("spot s7 leave0",A,q,slots=20,hold=30,leave=0)
    show("spot s7 leave1",A,q,slots=20,hold=30,leave=1)
    for rho in (1/3,1.0):
        B=E.pairs([(a,b) for a in V for b in V if a!=b],rho=rho); print("rho",rho)
        F=E.feats(B)
        for H in (7,14):
            show("pp pair-ridge",B,E.fit_pairs(B,F,H)[0],slots=20,hold=H)
        del F
        for n in ("s7","v14"): show("pp "+n,B,lay(B,S[n]),slots=20,hold=7)
