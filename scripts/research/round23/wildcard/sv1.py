"""Silver and gold into the COMEX settlement: by year, and the days after March 2025 (LSE bars) that no test has seen. Net of 0.5 tick + commission: silver $0.004, gold $0.10 an ounce a side."""
from aulib import *
for m,cl,c in (('XAG',805,.004),('XAU',810,.10)):
    C=Clock(metal(m)); D=pd.bdate_range('2010-06-01','2026-12-22'); hm=lambda k:'%02d:%02d'%((cl+k)//60,(cl+k)%60); g=lambda k:C.at('America/New_York',D,hm(k))[m+'USD']; a,b,z,q=g(-30),g(0),g(-60),g(30); pc=b.shift(1); r=a-pc; s=np.sign(r); y=s*(b-a)*1e4; cost=2*c/np.exp(a)*1e4; k=lambda t:(r.abs()>t); f=lambda v:'%+5.1f/%+4.1f(%d)'%(v.mean(),v.mean()/v.std()*v.count()**.5,v.count()); new=D>='2025-03-21'
    for t in (0,.01,.015,.03): print(m,t,'gross to 2025.3',f(y[k(t)&~new]),'FRESH',f(y[k(t)&new]),'net',f((y-cost)[k(t)&~new]),'FRESH net',f((y-cost)[k(t)&new]),'fall back 30m fresh',f((-s*(q-b)*1e4)[k(t)&new]))
    x=(y-cost)[k(.015)]; print(m,'net >1.5% by year, bp and days',' '.join(f'{i%100:02d}:{v.mean():+.0f}({len(v)})' for i,v in x.groupby(x.index.year)))
