from base import *
L=Lab()
# forward 7d vol-scaled net return minus same for the established-alt average
N=7
fwd=sum(L.net.shift(-i) for i in range(N)); alt=sum(L.alt.shift(-i) for i in range(N))
y=(fwd.sub(alt,axis=0)).where(L.live)
yv=y/L.vol
for nm,(a,b) in {"young 5-180":(5,180),"mid 180-730":(180,730)}.items():
    U=(L.age>=a)&(L.age<b)&(L.qv>1e6); print(nm,"n/day",U["2021":].sum(axis=1).mean().round(1),"mean excess 7d %",round(y.where(U).stack().mean()*100,2),"voladj",round(yv.where(U).stack().mean(),3))
    rows=[]
    for k,X in L.F.items():
        x=X.where(U); rk=x.rank(axis=1,pct=True).where(x.notna().sum(axis=1)>=10)
        r=[k]
        for q in range(4):
            m=(rk>q/4)&(rk<=(q+1)/4); s=yv.where(m).mean(axis=1); r.append(round(s.mean(),3))
        d=(yv.where(rk>.75).mean(axis=1)-yv.where(rk<=.25).mean(axis=1)).dropna()
        dd=d[::N]; r+= [round(dd.mean()/dd.std()*len(dd)**.5,1)]+[round(d[d.index.year==Y].mean(),2) for Y in range(2021,2027)]
        rows.append(r)
    print(pd.DataFrame(rows,columns="f q1 q2 q3 q4 t 21 22 23 24 25 26".split()).to_string(index=False))
