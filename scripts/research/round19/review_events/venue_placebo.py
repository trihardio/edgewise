"""Does the listing itself matter? Same dates and rule, but coins with no new listing: random liquid coins, and the coin with the closest 3-day move."""
from venue import *
E=events(); own={}
for e in E.itertuples(): own.setdefault(e.j,[]).append(int(e.i))
rng=np.random.default_rng(7); RND,JMP=[],[]; opn=lambda i,j: float(op[i,j])
for e in E.itertuples():
    i=int(e.i); 
    if i<366*24*2: continue                                   # 2022 on
    m=members(i,20,250); lo=np.asarray(op[i-72,m],float); no=np.asarray(op[i,m],float); q=np.nansum(np.asarray(qv[i-72:i])[:,m],0); old=i-first[m]>=504
    ok=np.isfinite(lo)&np.isfinite(no)&(q>=3e6)&old&np.array([all(abs(i-z)>720 for z in own.get(j,[])) for j in m]); m=m[ok]; u=no[ok]/lo[ok]-1
    rk=np.argsort(np.abs(u-e.jump))[:3]; pick=rng.choice(m,10,replace=False) if len(m)>=10 else m
    RND+= [(i,j,"r") for j in pick]; JMP+=[(i,m[k],"j") for k in rk]
class X: pass
def run(L,H,stop):
    r=[]
    for i,j,_ in L:
        e=X(); e.i=i; e.j=j; v=leg(e,H,True,stop); 
        if v is not None: r.append((T0[i],v[-1]))
    d=pd.DataFrame(r,columns="t r".split()); m=d.groupby(d.t.dt.strftime("%Y-%m")).r.mean(); return round(100*d.r.mean(),2),round(m.mean()/m.std()*len(m)**.5,1),d.groupby(d.t.dt.year).r.mean().mul(100).round(1).to_dict()
ev=[(int(e.i),int(e.j),"e") for e in E.itertuples() if e.i>=366*24*2]; print("events",len(ev),"jump of events median",E.jump.median().round(3))
for H in (3,7,14,30): print(H,"listing",run(ev,H,True),"\n   random coin",run(RND,H,True),"\n   same 3-day jump",run(JMP,H,True))
