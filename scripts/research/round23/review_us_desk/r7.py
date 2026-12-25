"""Engine A inside, luck checks, few-trades checks, hedge choice, bad bars."""
from r6 import *
m=yr>=2016; P=pack(); fd,rd,se=P; out=dict(np.load(H/"data/r6.npz")); base=out["mine"]; Wm=np.load(H.parent/"us_desk/data/eng5.npz")["Wm"]
x,i=run(*P,hedge=HL,eng=.1,EW=Wm,full=True); st("DESK + Engine A 10%",x); print("   engine money",i["eng"][m].mean().round(3)); diff("over FD",x,out["fd"]); out["eng"]=x; x2=run(*P,hedge=HL,eng=.1,EW=Wm,cost=2.); st("  2x costs",x2); out["eng2"]=x2
lag=np.vstack([Wm[:1],Wm[:-1]]); st("  engine weights a day late",run(*P,hedge=HL,eng=.1,EW=lag)); s16=int(np.searchsorted(days,np.datetime64("2016-01-01"))); gx=run(*P,hedge=HL,eng=.1,EW=Wm,grow=True,s0=s16); st("  $100,000 in 2016 compounding",gx); out["eng_grow"]=gx; np.savez(H/"data/r7.npz",**out)
# hedge: my own January choice among ten forms and none, on the desk's own lots
FM={(h,w):np.where(np.arange(T)>=0,h*flag(w),0) for h in (.5,1.) for w in (0,21,63,126)}; FM[(0,0)]=np.zeros(T); B={k:run(fd,hedge=v) for k,v in FM.items()}; H2=np.zeros(T); pick={}
for Y in range(2016,2027): q=(yr>=2015)&(yr<Y); k=max(B,key=lambda k:sh_(B[k][q])); pick[Y]=k; [H2.__setitem__(t,FM[k][t]) for t in range(T-1) if yr[t+1]==Y]
print("my January picks",pick); st("DESK, my own January hedge",run(*P,hedge=H2)); st("DESK, mean of the three filters",run(*P,hedge=(flag(21)+flag(63)+flag(126))/3))
# few trades
a=rd[(rd.w>0)&(yr[rd.e0]>=2016)].copy(); a["cw"]=np.minimum(a.w,.001*a.dv20.fillna(0)/1e5); a["r"]=1/a.eo-1; a["c"]=a.cw*(a.r-.0025); a["ov"]=a.r-(1/iwo[a.e0]-1); s=a.c.sort_values(ascending=False); print("RD trades",len(a),"mean over IWM %.2f%%"%(100*a.ov.mean()),"sum of contributions %.1f points, without the best 10 %.1f, 50 %.1f, without best and worst 50 %.1f"%tuple(100*v for v in (s.sum(),s[10:].sum(),s[50:].sum(),s[50:-50].sum())))
d=a.groupby("e0").c.sum(); print("days",len(d),"t by day %.1f"%(d.mean()/d.std()*len(d)**.5),"without best 20 days %.1f"%(100*d.sort_values()[:-20].sum())); print("SEC-priced (dead before 2024) trades",int((a.src==0).sum()),"mean %.2f%%"%(100*a.r[a.src==0].mean()),"others %.2f%%"%(100*a.r[a.src==1].mean()))
YS=np.load(H.parents[1]/"round19/us_factory/data/meta.npz")["YS"]; t=a.sort_values("c",ascending=False).head(12); print("best:",[(str(YS[j]),str(days[e]),round(100*r)) for j,e,r in zip(t.j,t.e0,t.r)]); st("DESK without 1/eo beyond +-15%",run(fd,rd[(1/rd.eo-1).abs()<.15],se,hedge=HL)); st("DESK without SEC-priced RD names",run(fd,rd[rd.src==1],se,hedge=HL)); st("DESK bought 16 bps worse (09:31)",run(*P,hedge=HL,rc=.0041)); st("DESK bought 50 bps worse (09:35)",run(*P,hedge=HL,rc=.0075))
# luck: scores shuffled among the eligible reports of each quarter
g=np.random.default_rng(5); res=[]
def shuf(f):
    f=f.copy(); q=f.e0.values//63
    for u in np.unique(q): i=np.flatnonzero(q==u); p=g.permutation(i); f.iloc[i,[f.columns.get_loc(c) for c in "zsg"]]=f.iloc[p][list("zsg")].values
    f["w"]=rdw(f); return f
for _ in range(30): res.append(st("",run(fd,shuf(rd),shuf(se),hedge=HL),show=False)["cagr"])
print("30 shuffles of RD and session scores: mean %.1f best %.1f"%(np.mean(res),max(res)))
# is the price raw? days on which price and return disagree by a factor over 1.5
Pp=np.load(H.parents[1]/"round19/us_factory/data/P.npy",mmap_mode="r"); Rr=np.load(H.parents[1]/"round19/us_factory/data/R.npy",mmap_mode="r"); n=0
J=np.unique(a.j)[:800]; 
for j in J: p=np.array(Pp[:,j],"f8"); r=np.array(Rr[:,j],"f8"); k=np.log(p[1:]/p[:-1])-np.log1p(np.maximum(r[1:],-.99)); n+=int((np.abs(k)>.4).sum())
print("split days seen in the raw price of 800 names",n)
