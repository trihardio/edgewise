"""1) Was round 21's 'late notice marks losers' (-0.4% v +1.4%) a calendar slip? 2) Trouble plus a good signal: by year, against equally volatile picks, by flag age."""
import sys; sys.argv=["x","ins"]
from us import *
import ins, fd, duckdb
E=pd.read_parquet(RR/"round21/vetoes/data/us_flags.parquet"); g=pd.read_parquet(RR/"round21/filing_drift_2/data/do_not_buy_going_concern.parquet"); E=pd.concat([E,pd.DataFrame({"kind":"going concern","j":g.j.astype("int32"),"k":np.searchsorted(days,g.known_evening.values.astype("datetime64[D]"),"right").astype("int32")})]); BY={kd:{j:np.sort(q.k.values) for j,q in x.groupby("j")} for kd,x in E.groupby("kind")}
def age(kinds,J,I):
    """sessions since the newest flag of these kinds, inf if none"""
    o=np.full(len(J),np.inf)
    for kd in kinds:
        for n,(j,i) in enumerate(zip(J,I)):
            v=BY[kd].get(j)
            if v is not None:
                a=np.searchsorted(v,i,"right")-1
                if a>=0: o[n]=min(o[n],i-v[a])
    return o
tt=lambda f,q: f"{len(f):4d} earn {100*f.mean():+.2f} (median {100*np.median(f):+.1f}, up {100*(f>0).mean():.0f}%) v {100*q.mean():+.2f} ({100*np.median(q):+.1f}) t {(f.mean()-q.mean())/np.sqrt(f.var()/len(f)+q.var()/len(q)):+.1f}"
if __name__=="__main__":
    x,B=ins.load(); J,I=x.j.values.astype(int),x.i.values; F=B.fwd(5); top=x.ok.values&(np.nan_to_num(x.q5.values,nan=-1)>=.9)&np.isfinite(F)
    cal=duckdb.sql(f"select distinct d from '{O19}/yh.parquet' where sym='SPY' and d>='2009-01-01' order by d").df().d.values.astype("datetime64[D]"); off=int(np.searchsorted(cal,days[0])); print("sessions between the two calendars",off)
    for nm,sh in (("right calendar",0),("round 21's calendar",off)):
        by=BY["nt"]; h=np.zeros(len(J),bool)
        for n in np.flatnonzero(top):
            v=by.get(J[n])
            if v is not None: a=np.searchsorted(v,I[n]+sh-63,"right"); h[n]=a<len(v) and v[a]<=I[n]+sh
        print("late notice within 63 sessions,",nm,tt(F[top&h],F[top&~h]))
    L,_=fd.load(); B2=fd.book(L); J2,I2=L["j"].astype(int),L["i"]; ok=L["ok"]&(L["mc"]>=5e7)&(yr[np.maximum(I2,0)]>=2014); F2=B2.fwd(21)
    for nm,JJ,II,FF,pools in (("INSIDER 5 sessions",J,I,F,{"top 10%":top}),("FILING 21 sessions",J2,I2,F2,{"all $50m-2bn":ok&(L["mc"]<2e9),"over .9":ok&(L["mc"]<2e9)&(L["g"]>.9),"over .97":ok&(L["mc"]<2e9)&(L["g"]>.97),"over .97 $50-300m":ok&(L["mc"]<3e8)&(L["g"]>.97),"worst 10%":ok&(L["mc"]<2e9)&(L["g"]<.1)})):
        for pn,p in pools.items():
            k=np.flatnonzero(p&np.isfinite(FF)); 
            for fn,kinds in (("late notice",["nt"]),("going concern",["going concern"]),("either",["nt","nt weak","nt doubt","going concern"])):
                a=age(kinds,JJ[k],II[k]); f=a<=126; print(nm,pn,fn,tt(FF[k][f],FF[k][~f]))
                if pn in("over .97","top 10%") and fn=="either":
                    y=yr[II[k]]; print("   by year",{int(q):(int((f&(y==q)).sum()),round(100*(FF[k][f&(y==q)].mean()-FF[k][~f&(y==q)].mean()),1)) for q in np.unique(y) if (f&(y==q)).sum()>2}); print("   by age",{f"{lo}-{hi}":(int(((a>=lo)&(a<hi)).sum()),round(100*FF[k][(a>=lo)&(a<hi)].mean(),1)) for lo,hi in ((0,21),(21,63),(63,126),(126,252),(252,504))})
                    R=B.R if nm[0]=="I" else B2.R; c=(B if nm[0]=="I" else B2).c[k]; sd=np.array([R[max(i-60,0):i,q].std() for i,q in zip(II[k],c)]); X=np.c_[np.ones(len(k)),f,sd,np.log((x.mc.values if nm[0]=="I" else L["mc"])[k]),*( [(y==q)*1. for q in np.unique(y)[1:]])]; m=np.isfinite(X).all(1); w=np.linalg.lstsq(X[m],FF[k][m],rcond=None)[0]; e=FF[k][m]-X[m]@w; V=np.linalg.inv(X[m].T@X[m]); V=V@((X[m]*e[:,None]).T@(X[m]*e[:,None]))@V; print("   with volatility, size and year held equal: flag adds",(100*w[1]).round(2),"t",(w[1]/V[1,1]**.5).round(1),"| swings flagged",sd[f].mean().round(3),"others",sd[~f].mean().round(3))
