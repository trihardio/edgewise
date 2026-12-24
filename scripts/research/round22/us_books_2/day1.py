"""The first day: news keeps being priced for hours after the open. Fresh reports bought at the opening auction and sold at the same close, or 1, 2, 3, 5 sessions later, net of the round trip, by score, spread and size; both ends of the score. Insider picks too."""
from us import *
import fd, ins
L,_=fd.load(); own=np.nan_to_num(np.load(D/"rel_age.npy"),nan=-1); I=np.maximum(L["i"],0); j=L["j"].astype(int); g=L["g"]; op=np.isfinite(L["eo"]); r1=np.where(op,1/L["eo"]-1,np.nan); r1=np.where((r1>-.9)&(r1<3),r1,np.nan); y=yr[I]; ok=(L["px"]>=2)&(L["i"]>=0)&np.isfinite(g)&op&(y>=2014); hs=L["hs"]; mkt=np.zeros(len(g))
B=fd.book(L); F={h:B.fwd(h) for h in (1,2,3,5)}
def st(x,d):
    m=np.isfinite(x); x,d=x[m],d[m]; k=pd.Series(x).groupby(d).mean(); return f"{len(x):5d} {100*x.mean():+.2f} (med {100*np.median(x):+.2f}, up {100*(x>0).mean():.0f}%, by day t {k.mean()/k.std()*len(k)**.5:+.1f})"
print("rows by size: under 50m, 50-300, 300-2000, 2bn+",[int((ok&(L['mc']>=a)&(L['mc']<b)).sum()) for a,b in ((0,5e7),(5e7,3e8),(3e8,2e9),(2e9,1e14))],flush=True)
for bn,a,b in (("50-300",5e7,3e8),("300-2000",3e8,2e9),("2bn+",2e9,1e14)):
    for sn,s0,s1 in (("spread<.2%",0,.002),(".2-.5%",.002,.005),(".5-1.5%",.005,.015)):
        for gn,g0,g1 in ((">.98",.98,1.1),(".95-.98",.95,.98),(".9-.95",.9,.95),(".8-.9",.8,.9),("<.05",-1,.05)):
            m=ok&(own<3)&(L["mc"]>=a)&(L["mc"]<b)&(hs>=s0)&(hs<s1)&(g>g0)&(g<=g1)
            if m.sum()<60: continue
            c=2*(hs[m]+.0005); s=-1 if g1<=.05 else 1; print(f"{bn:8s} {sn:9s} {gn:7s} gross open to close {st(s*r1[m],I[m])} | net {100*np.nanmean(s*r1[m]-c):+.2f} |"+" ".join(f"+{h}: {100*np.nanmean(s*F[h][m]-c):+.2f}" for h in F),flush=True)
x,Bi=ins.load(); q=np.nan_to_num(x.q5.values,nan=-1); ri=np.where(np.isfinite(x.eo),1/x.eo-1,np.nan); hc=x.cM.values
for a,b in ((.95,1.1),(.9,.95),(.7,.9)):
    for lo,hi in ((0,.003),(.003,.006),(.006,.05)): m=x.ok.values&(q>=a)&(q<b)&(hc>=lo)&(hc<hi)&(x.i.values>=sess("2013-01-01")); print(f"insider {a} cost {lo}-{hi} gross open to close {st(ri[m],x.i.values[m])} | net {100*np.nanmean(ri[m]-2*hc[m]):+.2f}") if m.sum()>50 else None
