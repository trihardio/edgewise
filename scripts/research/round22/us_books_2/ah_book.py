"""The books with an evening fill, on the months whose minute bars are here in one piece. Evening order: DELAY minutes after acceptance at the HIGH of the first traded minute, for at most SHARE of the dollars traded
from then to 20:00 (slot = account / names); what is left is bought at the next open, as today. ah_book.py <first month> <last month>"""
import sys
from us import *
import fd, ins; from hedge import hedge
a0,a1=sys.argv[1:3]; months=[str(m) for m in np.arange(np.datetime64(a0),np.datetime64(a1)+1)]; miss=[m for m in months if not (D/f"ah/{m}.parquet").exists()]; print("months",len(months),"missing",miss); ev=pd.read_parquet(D/"ah_ev.parquet"); ev=ev[ev.m.isin(months)&(ev.when=="evening")]; X={m:dict(tuple(pd.read_parquet(D/f"ah/{m}.parquet").sort_values(["ticker","t"]).groupby("ticker"))) for m in months if m not in miss}
def fills(delay,share,slot,last_hour=20,mark="high",maxup=9.):
    """(book, j, i) -> (average price over last close as share f in the evening, f)"""
    o={}
    for r in ev.itertuples():
        by=X.get(r.m)
        if by is None: continue
        for s in dict.fromkeys(filter(None,(r.ys,r.tk if isinstance(r.tk,str) else None))):
            b=by.get(s,by.get(s.replace("-",".")))
            if b is not None: break
        if b is None: continue
        pv=pd.Timestamp(r.prev); t=b.t.values; reg=b[(t>=np.datetime64(pv+pd.Timedelta(hours=15)))&(t<np.datetime64(pv+pd.Timedelta(hours=16)))]
        if not len(reg) or abs(reg.close.iloc[-1]/r.last-1)>.03: continue
        e=max(pd.Timestamp(r.et),pv+pd.Timedelta(hours=16)); n=b[(t>=np.datetime64((e+pd.Timedelta(minutes=delay)).ceil("min")))&(t<np.datetime64(pv+pd.Timedelta(hours=last_hour)))]
        if not len(n): continue
        h=n[mark].values; v=(n.close*n.volume).values*share; c=np.cumsum(v); need=slot; f=min(1.,c[-1]/need); k=int(np.searchsorted(c,need)); w=np.diff(np.r_[0,np.minimum(c,need)]); p=(w*h).sum()/max(w.sum(),1e-9)/r.last
        if p-1>maxup or w.sum()<=0: continue
        o[r.book,r.j,r.i]=(p,f)
    return o
def apply(book,j,i,eo,fl):
    """effective open/close of the entry day after the evening part"""
    q=eo.copy(); n=0; r=None
    for k in np.flatnonzero(np.isfinite(eo)):
        z=fl.get((book,int(j[k]),int(i[k])))
        if z: r=(1+float(RX[i[k],j[k]]))*eo[k]; q[k]=eo[k]*(z[1]*z[0]+(1-z[1])*r)/r; n+=1
    return q,n
L,_=fd.load(); own=np.nan_to_num(np.load(D/"rel_age.npy"),nan=-1); B=fd.book(L); M0,I0=fd.grid(B,L); Mf,If=fd.grid(B,L,own<3); Cb,Cf=pick(M0),pick(Mf); x,Bi=ins.load(); s0=str(np.datetime64(a0+"-01")); s1=str(min(np.datetime64(a1)+1,np.datetime64("2026-12")))+"-01"; m=(days>=np.datetime64(s0))&(days<np.datetime64(s1)); rows=[]
def st(r): return stats(r,s0,s1)
def cmp(tag,r,b): s,q=st(r),st(b); d=(r-b)[m]; mo=pd.Series(d).groupby(mon[m]).sum(); print(f"{tag:58s} {s['cagr']:6.1f}% Sh {s['sh']:.2f} DD {s['dd']:.0f} | today's fill {q['cagr']:6.1f}% Sh {q['sh']:.2f} DD {q['dd']:.0f} | gain {d.mean()*25200:+.1f} points a year, t {d.mean()/d.std()*len(d)**.5:+.1f}, months better {(mo>0).sum()}/{(mo!=0).sum()} | "+" ".join(f"{k}:{v:.0f}({q['years'][k]:.0f})" for k,v in s["years"].items()),flush=True); rows.append(["evening fill",tag,s["cagr"],s["sh"],f"today's fill {q['cagr']:.1f}, {a0} to {a1}"])
bi,_=ins.book(x,Bi); bf,vf=chain(Mf,Cf,If); bb=chain(M0,Cb); hf0=hedge(bf,vf)[0]; keep={}
for delay,share,acct,mark in ((30,.2,1e5,"high"),(5,.2,1e5,"high"),(60,.2,1e5,"high"),(30,.2,1e5,"close"),(30,.2,2e4,"high"),(30,.1,1e5,"high"),(30,.2,5e5,"high")):
    tag=f"{delay} min, {100*share:.0f}% of volume, ${acct/1e3:.0f}k, {mark}"; fl=fills(delay,share,acct/15,mark=mark); eo,n=apply("filing",L["j"].astype(int),L["i"],L["eo"],fl); B2=fd.book(L); B2.eo=eo; M1,I1=fd.grid(B2,L,own<3); r,v=chain(M1,Cf,I1); cmp("Filing Drift fresh: "+tag,r,bf); cmp("     hedged",hedge(r,v)[0],hf0)
    if (delay,mark,acct,share)==(30,"high",1e5,.2): M3,_=fd.grid(B2,L); cmp("Filing Drift as on paper: "+tag,chain(M3,Cb),bb); keep["fd"]=r; keep["fdh"]=hedge(r,v)[0]
    eo,n=apply("insider",x.j.values.astype(int),x.i.values.astype(int),x.eo.values.copy(),fl); Bk=Book(x.j.values.astype(int),x.i.values,eo,x.cM.values,x.q5.values); r,_=ins.book(x,Bk); cmp("Insider Scorecard: "+tag,r,bi)
    if (delay,mark,acct,share)==(30,"high",1e5,.2): keep["ins"]=r
    if (delay,mark,acct,share)==(5,"high",1e5,.2): keep["ins5"]=r
    z=np.array(list(fl.values())); print("     evening fills",len(z),"of",len(ev),"average part of the slot filled",z[:,1].mean().round(2))
np.savez(D/f"ah_book_{a0}_{a1}.npz",m=m,bf=bf,hf0=hf0,bi=bi,bb=bb,**keep); trial(rows)
