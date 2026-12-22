"""Gap to the lab, market exposure, and fills that open at the price limit."""
from idx import *
m=load(); a=feed(); s=sigP(m,a)+sigS(m,a)+sigH(m); r,t=book(m,s)
L=pd.read_csv(R/"scripts/research/round19/events/returns_idx_event_book.csv",parse_dates=["date"]).set_index("date").ret; c=pd.read_csv(D/"idx_roll.csv",parse_dates=["date"]).set_index("date").ret
print("corr own roll vs lab",round(c.corr(L),3),"lab 2024-26",st(L["2024":]),yr(L["2024":]))
x=pd.concat([c,m["mkt"]],axis=1).dropna(); x.columns=["r","k"]; X=np.column_stack([np.ones(len(x)),x.k,x.k.shift().fillna(0)]); b,*_=np.linalg.lstsq(X,x.r,rcond=None); e=x.r-X@b; se=np.sqrt(e.var()*np.linalg.inv(X.T@X)[0,0]); print("beta",b[1:].sum().round(2),"alpha a year %.1f%% t %.1f"%(b[0]*24500,b[0]/se))
op=[(z.i,z.code,m["open"][z.code].iat[z.i]/m["prev"][z.code].iat[z.i]) for z in t[t.t>="2024"].itertuples()]; k=[(i,c) for i,c,q in op if q>=1.19]; k2=[(i,c) for i,c,q in op if q>=1.09]; print("entries",len(op),"open 19%+ up",len(k),"9%+",len(k2),"open unknown",sum(not q>0 for *_,q in op))
for n,q in (("skip 19%+",k),("skip 9%+",k2)): y=book(m,s,skip=set(q))[0]["2024":]; print(n,st(y),yr(y))
w=t[t.t>="2024"]; g=w.groupby(w.t.dt.to_period("M")).ret.mean(); print("months",len(g),"t by month",round(g.mean()/g.std()*len(g)**.5,2),"top 10 share of summed trade return",round(w.ret.nlargest(10).sum()/w.ret.sum(),2)); print(w.groupby(["k",w.t.dt.year]).ret.agg(["size","mean","median"]).round(2).to_string())
