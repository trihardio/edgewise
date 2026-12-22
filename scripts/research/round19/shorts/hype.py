"""Hype fades on coins aged 60-400 days: after a big run, short the first weak day. Same exits and hedge as the listing short. Placebo = no run-up."""
from sigs import *; import t2; from hedges import series
H=series(); D=t2.D
ex=[]
for k,(a,at,cls) in D.coins.items():
    d=daily(np.asarray(a)); lo=d.l.rolling(20,min_periods=10).min(); hi=d.h.rolling(20,min_periods=10).max(); med=d.q.rolling(30,min_periods=15).median()
    ex.append(pd.DataFrame({"day":d.index,"key":k,"run":(hi/lo).shift(1),"off":(d.c/hi-1).shift(1),"vs":(d.q.rolling(3).mean()/med).shift(1),"r7":(d.c/d.c.shift(7)-1).shift(1)}))
t=table(D,1e6).merge(pd.concat(ex),on=["day","key"]); A=(t.age>=60)&(t.age<=399); wk=(t.r1<0)&(t.clv<.5); dist=t.hh5.clip(upper=.6)
for nm,m in {"placebo weak":A&wk,"run>2":A&wk&(t.run>2),"run>3":A&wk&(t.run>3),"run>3 off>-30%":A&(t.r1<0)&(t.run>3)&(t.off>-.3),"run>3 off<-40%":A&wk&(t.run>3)&(t.off<-.4),"run>5":A&wk&(t.run>5),"r7>50% down day":A&(t.r1<0)&(t.r7>.5),"r7>100% down day":A&(t.r1<0)&(t.r7>1),"vol spike x5 weak":A&wk&(t.vs>5)}.items():
    for xn,kw in {"v0":{},"h20":dict(tgt=0,part=0,be_r=0,tstop=20)}.items():
        T,M=run(D,*frames(t,m,dist),**kw); x=book(T,M,.01,.1,1.,H.mix,1.5,end="2026-11-30"); s=stat(x,"2021-01-01"); T["y"]=T.t.dt.year
        print(f"{nm:20s} {xn} n {len(T)} R {T.R.mean():+.3f} cagr {s['cagr']:.1f} sr {s['sr']:.2f} dd {s['dd']:.0f}",T[T.y>2020].groupby("y").R.mean().round(2).tolist())
