"""Insider Scorecard: only stocks whose measured spread is small, the limit chosen each January from the past; bought at the same close when the report came before 15:00."""
from us import *
import ins
x,B0=ins.load(); h=pd.read_parquet(D/"ins_hr.parquet"); i=x.i.values.astype(int); j=x.j.values.astype(int); same=days[np.minimum(i-1,T-1)]==h.d.values.astype("datetime64[D]"); prev=np.array([np.isfinite(RX[a-1,b]) for a,b in zip(i,j)]); early=(h.hr.values<15)&same&prev
x2=x.copy(); x2.loc[early,"i"]=i[early]-1; x2.loc[early,"eo"]=np.nan; B=Book(j,x2.i.values,x2.eo.values,x2.cM.values,x2.q5.values); b,vb=ins.book(x,B0); a0="2015-01-01"; show("base",b,a0); hs=x.cM.values-.0005; LIM=(9.,.015,.01,.008,.006,.004,.003); R={}; rows=[]
for c in (1.,2.):
    for l in LIM:
        r,v=ins.book(x2,B,hs<=l,cost=c); R[c,l]=(r,v); s=show(f"half-spread to {100*l:.1f}%, cost x{c:.0f}",r,a0); rows.append(["insider spread",f"{l} x{c}",s["cagr"],s["sh"],""])
def roll(c):
    o,v,p=np.zeros(T),np.zeros(T),{}
    for Y in range(2015,2027): m=(yr>=2013)&(yr<Y); k=max(LIM,key=lambda l:R[c,l][0][m].mean()/R[c,l][0][m].std()); p[Y]=k; o[yr==Y]=R[c,k][0][yr==Y]; v[yr==Y]=R[c,k][1][yr==Y]
    return o,v,p
r,v,p=roll(1.); s=show("ROLLING, limit chosen each January",r,a0); print(p,dl(r,b,a0),"invested",v[yr>=2015].mean().round(2)); show("  2x costs",roll(2.)[0],a0); rows.append(["insider spread","rolling",s["cagr"],s["sh"],""]); m=yr>=2015; X=np.c_[np.ones(m.sum()),IWM[m],SPY[m]]; y=r[m]-TB[m]; w=np.linalg.lstsq(X,y,rcond=None)[0]; e=y-X@w; print("beta",w[1:].round(2),"beyond the market",(w[0]*25200).round(1),"t",(w[0]/np.sqrt(np.linalg.inv(X.T@X)[0,0]*e.var())).round(1)); np.savez(D/"ins_cheap.npz",r=r,b=b,v=v); trial(rows)
