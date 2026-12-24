"""Design look 4 (2017-2022 only): overnight hold by state, agreement of NQ and ES, opening-range break, day filters."""
import csv, warnings, numpy as np, pandas as pd
warnings.filterwarnings("ignore")
from lib import G, B0
from nb import P, EW, path, pnl, sh
W=csv.writer(open("trials.csv","a",newline=""))
def t(x): x=x[~np.isnan(x)]; return x.mean()/x.std()*len(x)**.5
def show(n,r):
    r=pd.Series(r).fillna(0); print(f"  {n:34s} {r.mean()*1e4:6.2f}bp/day n{(r!=0).sum():5d} sh {sh(r):5.2f}"); W.writerow(["x4",n,"",round(sh(r),3),1])
ps={k:P(G(k,None,"2023-01-01")) for k in ("NQ","ES")}
for k,p in ps.items():
    g=p.g; print("==",k)
    c2=2*g.cost/p.O
    prev16=np.r_[np.nan,p.fill[:-1,78]]                       # 16:00 open of the day before
    last=pd.DataFrame(g.close).ffill(axis=1).iloc[:,-1].to_numpy(); first=pd.DataFrame(g.open).bfill(axis=1).iloc[:,0].to_numpy()
    ew=np.array([d in EW for d in p.days]); brk=np.where(ew,np.r_[np.nan,first[1:]/last[:-1]],1.0)
    on=p.O/(prev16*brk)-1-c2
    late=np.r_[np.nan,(p.x[:,-1]/p.x[:,65]-1)[:-1]]; dayr=np.r_[np.nan,(p.x[:,-1]/p.Cp-1)[:-1]]
    pin=np.r_[np.nan,((p.x[:,-1]-np.nanmin(p.lo,1))/(np.nanmax(p.hi,1)-np.nanmin(p.lo,1)))[:-1]]   # close within the range
    show("overnight always",on); show("overnight after late selling",np.where(late<0,on,0)); show("overnight after late buying",np.where(late>0,on,0))
    show("overnight after down day",np.where(dayr<0,on,0)); show("overnight after close in low third",np.where(pin<.33,on,0)); show("overnight after close in top third",np.where(pin>.67,on,0))
    rth=p.fill[:,78]/p.fill[:,0]-1-c2
    show("day long after down day",np.where(dayr<0,rth,0)); show("day long after close in low third",np.where(pin<.33,rth,0))
pos={k:np.mean([path(p,offset=o,exit="vwap",mult=.75) for o in range(6)],0) for k,p in ps.items()}
d=ps["NQ"].days.intersection(ps["ES"].days); assert len(d)==len(ps["NQ"].days)==len(ps["ES"].days)
print("== agreement");
for k,o in (("NQ","ES"),("ES","NQ")):
    p=ps[k]; a=pos[k]; b=pos[o]
    for n,q in (("alone",a),("only with the other's sign",np.where(a*b>0,a,0)),("min size of both",np.sign(a)*np.where(a*b>0,np.minimum(abs(a),abs(b)),0)),("mean of both signals",(a+b)/2)):
        g,c=pnl(p,q); show(f"{k} {n}",g-c)
print("== opening range, 5 minutes, hold to close or stop at the other end")
for k,p in ps.items():
    g=p.g; h,l=p.hi[:,0],p.lo[:,0]; op,cl=p.O,p.x[:,0]; s=np.sign(cl-op); body=np.abs(cl-op)/(h-l)
    e=p.fill[:,1]; stop=np.where(s>0,l,h); ex=p.fill[:,78].copy(); done=np.zeros(len(e),bool)
    for j in range(1,78):
        hit=~done&(((s>0)&(p.lo[:,j]<=stop))|((s<0)&(p.hi[:,j]>=stop)))
        o=p.fill[:,j]; ex=np.where(hit,np.where(s>0,np.minimum(stop,o),np.maximum(stop,o)),ex); done|=hit
    r=(s*(ex-e)-2*g.cost)/op
    for b in (0,.25,.5): show(f"{k} ORB body>={b}",np.where((body>=b)&(s!=0),r,0))
