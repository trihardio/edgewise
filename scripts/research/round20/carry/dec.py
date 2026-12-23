import eng as E, numpy as np, pandas as pd
tb=E.tbill(); V=("bn","by","hl"); A=E.pairs([(l,v) for l in ("spot","gs","bs") for v in V],sqmin=5e5); s=E.lay(A,E.simple(V,7)); log=[]
x,dep,fo=E.run(A,s,tb,"2025-06-01","2026-12-21",slots=10,hold=20,leave=0,swap=.02,log=log)
print("daily %",(x["2026-11-25":]*100).round(2).tolist()); print("dep",dep["2026-11-25":].round(2).tolist())
t=pd.DataFrame(log,columns="pair a b net w".split()); print(t[t.b>="2026-11-28"].assign(net=lambda d:(d.net*100).round(2),w=lambda d:d.w.round(3)).to_string())
g=pd.DataFrame(A["gain"],E.IDX,A["name"]); f=pd.DataFrame(A["fund"],E.IDX,A["name"])
for p in t[t.b>="2026-11-28"].sort_values("net").pair.unique()[:4]:
    c,k=p.split(":"); L,S=k.split(">"); z=pd.DataFrame(dict(spot=E.P(L,"o")[c],perp=E.P(S,"o")[c],hi=E.P(S,"h")[c],fund=f[p]*1e4,gain=g[p]*1e4,q=E.P(L,"q")[c]/1e6))["2026-11-27":"2026-12-22"]; print(p); print(z.round(4).to_string()[:1500])
