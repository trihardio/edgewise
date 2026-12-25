"""Overlays on top of round 23's new accounts, in the portfolio lab's own simulator. The day half gets only the margin the overlay leaves (by day, holding rates), and the overlay only what the evening leaves.
Added = planned points a year at the same bad-case fall as the account without the overlay; 1x and 2x costs. Usage: port.py <set>"""
import sys; sys.dont_write_bytecode=True
from pathlib import Path
import numpy as np, pandas as pd
O=Path(__file__).resolve().parent; import over as V
sys.path.insert(0,str(O.parent/"portfolio")); import base23 as B, inspect
from base23 import *
EX={"x":None}; src=inspect.getsource(B.put_day); a="u = used(w, m, desk, small, moc)"; assert src.count(a)==1; 
G=dict(B.__dict__); G["EX"]=EX; exec(compile(src.replace(a,a+" + (0. if EX['x'] is None else EX['x'].reindex(USE.index).fillna(0))"),"put","exec"),G); put=G["put_day"]
NEW=["f_net","l_net","v_new","t_new","engineA","desk_new"]
Y0={}
def ser_(x,n=''): m=(V.yr>=Y0.get(n,2016))&(np.arange(V.T)<V.LAST_T); return M.day(pd.DataFrame(dict(d=pd.Series(V.days[m]).astype(str),r=x[m])))
def margin(W_,n,s1,s2,h=.5,size=1.):
    R,R2,T,D=(z.copy() for z in W_); M.PL[n]="us"; M.G[n]=0.; M.WHEN[n]="now"; M.ALL[n]=(None,"us",0,h,None,0,None,"USD","now"); M.NAMES.append(n) if n not in M.NAMES else 0; i=(R.index>=s1.index[0])&(R.index<=END)
    for Z,s in ((R,s1),(R2,s2)): z=s.reindex(R.index); z[i]=z[i].fillna(0); Z[n]=z
    t=M.plan(R,[n]).loc[n].copy(); r=R.loc[:END,n].dropna(); mu=min(r.mean(),r["2022":].mean())*365; t["mean"],t["a"],t["b"]=mu,mu*t.years/(t.years+2)*h if mu>0 else mu,r.mean()*365-1.75*t.vol/t.years**.5; t["plan"]=min(t.a,t.b); t["x2"]=(np.log1p(R.loc[:END,n]).mean()-np.log1p(R2.loc[:END,n]).mean())*365; T.loc[n]=t.reindex(T.columns); D[n]=M.dense(R,[n])[n]; OVER[n]=size; return R,R2,T,D
W=world(0); BASE={}
def base(a,small=.5):
    if (a,small) not in BASE: OVER.clear(); EX["x"]=None; cap,fc,fu=ACC[a]; v=put(*W,NEW,cap,fc,fu,small=small); BASE[a,small]=row(v,"base",NEW+["dayh"],cap,fc,fu,"net",KEEP[a]); print(a,small,"base",{k:float(BASE[a,small][k]) for k in ("plan","bad","half","plan2","bad2","t_yr","t_dd","t_x2")},"day cut",STATE["cut"],flush=True)
    return BASE[a,small]
ROWS=[]
def go(a,name,qs,small=.5,h=.5,dayhalf=True,**pk):
    """qs: {name: (1x dict, 2x dict)}"""
    b=base(a,small); OVER.clear(); cap,fc,fu=ACC[a]; EX["x"]=sum(pd.Series(q[0]["day"],V.DI) for q in qs.values()); w=put(*W,NEW,cap,fc,fu,small=small,**pk) if dayhalf else W; cut,room=STATE["cut"],float(STATE["room"]["2022":].mean()); pl=[]
    for n,(q1,q2) in qs.items(): w=margin(w,n,ser_(q1["ret"],n),ser_(q2["ret"],n),h); pl.append(round(100*float(w[2].loc[n,"plan"]),1))
    r=row(w,name,NEW+(["dayh"] if dayhalf else [])+list(qs),cap,fc,fu,"net",KEEP[a]); g=gain(r["x"],b["x"]); g2=gain(r["x2"],b["x2"]); k=add(r,b); o=dict(account=a,name=name,small=small,book_plan=pl,plan=float(r["plan"]),bad=float(r["bad"]),plan2=float(r["plan2"]),bad2=float(r["bad2"]),half=float(r["half"]),add=float(k[0]),lo=float(k[1]),hi=float(k[2]),add2=float(add(r,b,True)),t_yr=float(r["t_yr"]),t_dd=float(r["t_dd"]),gain=g["gain"],t=g["t"],gain2=g2["gain"],day_cut=cut,day_size=round(room,2)); ROWS.append(o)
    print(f"{a[:6]} {name:34s} s{small} books plan {pl} | plan {o['plan']:.1f} bad {o['bad']:.1f} | ADDED {o['add']:+.1f} ({o['lo']:+.1f} to {o['hi']:+.1f}) 2x {o['add2']:+.1f} | tested {o['gain']} t {o['t']} 2x {o['gain2']} | day half cut {cut}% size {room:.2f}",flush=True); OVER.clear(); EX["x"]=None; return r
two=lambda f:(f(1.),f(2.))
if __name__=="__main__":
    S=sys.argv[1]
    for a in ("steady","aggressive"):
        if S=="a":
            for n in ("over5","over72"): go(a,n,{"o1":two(lambda c:V.make(n,cost=c))}); go(a,n+" small 100%",{"o1":two(lambda c:V.make(n,cost=c,small=1.))},1.)
            go(a,"over5 half hedge",{"o1":two(lambda c:V.make("over5",cost=c,hr=.5))}); go(a,"over5 desk's hedge filter",{"o1":two(lambda c:V.make("over5",cost=c,hf=V.HL))}); go(a,"over5 cap .5",{"o1":two(lambda c:V.make("over5",cost=c,cap=.5))})
            for n in ("keptH","keptI"): go(a,n+" cap .4",{"o1":two(lambda c:V.make(n,cost=c,cap=.4))})
            go(a,"ovn .1",{"o1":two(lambda c:V.series("ovn",.1,c))},h=.25); go(a,"ovn .25",{"o1":two(lambda c:V.series("ovn",.25,c))},h=.25); go(a,"repweek file",{"o1":two(lambda c:V.series("repweek",1.,c))})
        if S=="b":
            for sm in (.5,1.):
                for df in (0.,.32): go(a,f"over5 auction dayfirst {df}",{"o1":two(lambda c:V.make("over5",cost=c,auc=1,dayfirst=df,small=sm))},sm)
                go(a,"over72 auction dayfirst",{"o1":two(lambda c:V.make("over72",cost=c,auc=1,dayfirst=.32,small=sm))},sm)
                go(a,"night 1x",{"nq":two(lambda c:V.night(1.,c,sm))},sm)
            go(a,"over5 table cost dayfirst",{"o1":two(lambda c:V.make("over5",cost=c,dayfirst=.32))}); go(a,"night .5x",{"nq":two(lambda c:V.night(.5,c))}); go(a,"night 1x +1bp a side",{"nq":two(lambda c:V.night(1.,c,bp=c))}); go(a,"always night 1x",{"nq":two(lambda c:V.night(1.,c,mode="always"))})
            f=lambda c:V.make("over5",cost=c,auc=1,dayfirst=.32); go(a,"over5 auction + night",{"o1":two(f),"nq":two(lambda c:V.night(1.,c,other=f(c)))})
            go(a,"over5 auction, no day half",{"o1":two(lambda c:V.make("over5",cost=c,auc=1))},dayhalf=False); go(a,"night, no day half",{"nq":two(lambda c:V.night(1.,c))},dayhalf=False)
        if S=="c":
            Y0["nq"]=2020; cut=lambda q,a_="2020-02-20",b_="2020-04-30": q|dict(ret=np.where((V.DI>=a_)&(V.DI<=b_),0,q["ret"]))
            go(a,"night 1x from 2020",{"nq":two(lambda c:V.night(1.,c))}); go(a,"night 1x, March 2020 out",{"nq":two(lambda c:cut(V.night(1.,c)))}); go(a,"night .5x, March 2020 out",{"nq":two(lambda c:cut(V.night(.5,c)))})
            for x in (.1,.25,.5): go(a,f"desk +{x}",{"dk":two(lambda c:V.more(x,c))})
            go(a,"desk +0.25 dayfirst",{"dk":two(lambda c:V.more(.25,c,dayfirst=.32))}); go(a,"desk +0.25 small 100%",{"dk":two(lambda c:V.more(.25,c,1.))},1.); go(a,"desk +0.25, March 2020 out",{"dk":two(lambda c:cut(V.more(.25,c)))})
            go(a,"over5 auction dayfirst, March 2020 out",{"o1":two(lambda c:cut(V.make("over5",cost=c,auc=1,dayfirst=.32)))}); go(a,"over5 auction half size",{"o1":two(lambda c:V.make("over5",.5,cost=c,auc=1))})
        if S=="d":
            for sm in (.5,1.):
                for l in (1.,1.25,1.5,2.): go(a,f"desk lots x{l}",{"dk":two(lambda c:V.native(l,c,sm))},sm)
            h=lambda c:V.make("over5",.5,cost=c,auc=1)
            for l in (1.25,1.5): go(a,f"desk lots x{l} + half Overlooked",{"dk":two(lambda c:V.native(l,c)),"o1":two(h)})
            go(a,"half Overlooked small 100%",{"o1":two(lambda c:V.make("over5",.5,cost=c,auc=1,small=1.))},1.); go(a,"third Overlooked",{"o1":two(lambda c:V.make("over5",.33,cost=c,auc=1))}); go(a,"half Overlooked all 72",{"o1":two(lambda c:V.make("over72",.5,cost=c,auc=1))}); go(a,"half Overlooked, table cost",{"o1":two(lambda c:V.make("over5",.5,cost=c))})
        if S=="e":
            fin=lambda c,small=.5,size=1/3,**k:V.make("over5",size,cost=c,small=small,dayfirst=.1,careful=k.pop("careful",1),**k)
            go(a,"FINAL third, careful, $100k",{"o1":two(fin)}); go(a,"FINAL $300k",{"o1":two(lambda c:fin(c,careful=3))}); go(a,"FINAL small 100%",{"o1":two(lambda c:fin(c,1.))},1.); go(a,"FINAL day half first",{"o1":two(lambda c:V.make("over5",1/3,cost=c,dayfirst=.32,careful=1))})
            go(a,"FINAL size .2",{"o1":two(lambda c:fin(c,size=.2))}); go(a,"FINAL size .5",{"o1":two(lambda c:fin(c,size=.5))})
            q=[V.make("over5",1/3,auc=1,dayfirst=.1,shuffle=j) for j in range(20)]; order=np.argsort([x["ret"].sum() for x in q]); go(a,"shuffled, middle one",{"o1":(q[order[10]],q[order[10]])}); go(a,"shuffled, best one",{"o1":(q[order[-1]],q[order[-1]])})
            no=lambda c,y:(lambda x:x|dict(ret=np.where(V.yr==y,0,x["ret"])))(fin(c)); go(a,"FINAL without 2024",{"o1":two(lambda c:no(c,2024))}); go(a,"FINAL spread 3% over bills",{"o1":two(lambda c:fin(c,spread=.03))})
        if S=="g":
            fin=lambda c,size=1/3,**k:V.make("over5",size,cost=c,dayfirst=.1,careful=1,**k); sh=two(lambda c:V.series("shield",1.,c)); [V.s3("shield hedged",x["ret"],q=x) for x in sh]
            go(a,"Shield, hedged, 1x",{"sh":sh}); go(a,"Shield, hedged, .33x",{"sh":two(lambda c:V.series("shield",1/3,c))}); go(a,"FINAL, desk's hedge filter",{"o1":two(lambda c:fin(c,hf=V.HL))})
            go(a,"FINAL, day half at 8% margin",{"o1":two(fin)},qm=.08); go(a,"full size, day half at 8% margin",{"o1":two(lambda c:fin(c,1.))},qm=.08); go(a,"FINAL + desk lots x1.25",{"o1":two(fin),"dk":two(lambda c:V.native(1.25,c))}); go(a,"FINAL + night .5",{"o1":two(fin),"nq":two(lambda c:V.night(.5,c,other=fin(c)))})
    if S=="f":                                                      # moonshot: US at 1.25x (Engine A 0.27, desk 1.0)
        V.WE,V.WD=.27,1.; V.CASHF=np.maximum(0,V.FREE-.27); a="moonshot"
        for n,z in (("FINAL third",1/3),("FINAL size .2",.2)): go(a,n,{"o1":two(lambda c:V.make("over5",z,cost=c,dayfirst=.1,careful=1))})
    pd.DataFrame(ROWS).to_csv(O/f"data/port_{S}.csv",index=False)
