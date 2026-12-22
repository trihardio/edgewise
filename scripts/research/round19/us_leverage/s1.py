from lib import *
import itertools
out={}; rows=[]
for u in ("NDX","SPX"):
    px=I[u]; r=P[u]
    v={n:r.rolling(n).std()*252**.5 for n in (20,60)}
    v["ew"]=(r**2).ewm(span=32).mean()**.5*252**.5
    for n,b in [(0,0),(100,.02),(150,.02),(200,0),(200,.02),(200,.04),(250,.02)]:
        tr=hyst(px,n,b) if n else pd.Series(1.,px.index)
        for vn,tv in [(None,3.0),(None,2.0),(None,1.0)]+[(k,t) for k in (20,60,"ew") for t in (.25,.35,.5)]:
            L=tr*(tv if vn is None else (tv/v[vn]).clip(upper=3))
            W=lever(u,snap(L)); x,t=run(W); k=f"{u} sma{n} b{b} vol{vn} t{tv}"
            out[k]=x; s=st(x,"1973-01-01"); rows.append(("s1",k,"1973",s))
            print(k.ljust(34),s, "|00-12",list(st(x,"2000","2012").values()),"|13-26",list(st(x,"2013").values()),"to",round(t.mean()*252,1))
pd.DataFrame(out).astype("float32").to_parquet("data/s1.parquet"); log(rows)
