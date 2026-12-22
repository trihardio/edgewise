import sys; sys.path.insert(0,"./src")
from cascade import *
from edgewise.forwardtest import cascade_rebound as cr
a=T.get_loc(pd.Timestamp("2022-01-01",tz="UTC")); H0=int(T[a].timestamp())//3600; z=cum(SIG["mix"],4); worst=0; mine=[]; free=0; rule=cr.PICKS["2026"]
# week by week, only the ranked coins of its months
for i in range(a,len(T),168):
    lo,hi=i-6,min(i+168,len(T)); names={}
    for h in (lo,hi-1):
        k=KP[mon[h]]; jj,rk=MEM[k]; o=[f"-{x}" for x in range(100)]
        for u,w in zip(jj,rk):
            if w<=100: o[w-1]=S[u]
        names[str(mon[h])]=o
    al=sorted({s for v in names.values() for s in v if s in J}); jj=[J[s] for s in al]; idx=range(H0+lo-a,H0+hi-a)
    f=cr.falls(pd.DataFrame(np.asarray(cl[lo:hi,jj],float),idx,al),pd.DataFrame(np.asarray(qv[lo:hi,jj],float),idx,al),names,rule).to_numpy()[6:]
    worst=max(worst,np.nanmax(np.abs(f-z[i:hi]))); mine+=list(f)
t1=[]; free=0
for n,x in enumerate(mine):
    if n<free or x>rule["fall"]: continue
    t1.append(n+a); free=n+25
t2=[t[0] for t in trades("mix","41-100",4,-.09,24) if t[0]>=a]
print("hours",len(mine),"largest gap",worst,"signals mine",len(t1),"reviewer",len(t2),"same hours",t1==t2)
