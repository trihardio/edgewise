import warnings; warnings.filterwarnings('ignore')
from rebuild import *
"""What live.py really trades: only the versions on index funds. (a) best 10% of those alone, (b) the best 76 of all 1,536 with the stock group thrown out afterwards."""
fl,oo,dt,rf,ix=setup(); b=rf.to_numpy()*dt; m=(ix>="2011-01-01")&(ix<="2026-12-18"); X=(oo.fillna(0).to_numpy()-b[:,None])[m]
def rep(t,q,s):
    g=pd.Series(book(q,s,oo,dt,rf),ix)[m]; B,T=ols(g.to_numpy()-b[m],X); print(t,{k:round(float(v),2) for k,v in stats(g,pd.Series(b,ix)).items()},"avg %.2f alpha %.1f t %.2f"%((q+s)[m].mean(),B[0],T[0]))
V,W,Q,q,s,N=build(fl,oo,dt,rf,ix); rep("all, best 153",q,s)
W=roll(V,None,ix,76); keep=np.array([n[0]!="stock" for n in N]*2); W=W*keep; W=W/np.maximum(W.sum(1,keepdims=True),1e-9); rep("live.py way",(W[:,:768]*Q).sum(1),(W[:,768:]*Q).sum(1))
_,_,_,q,s,_=build(fl[["index","ndx","spx"]],oo,dt,rf,ix,top=115); rep("index funds only, best 10%",q,s)
_,_,_,q,s,_=build(fl[["index","ndx","spx","stock"]],oo,dt,rf,ix,c=1e-3); rep("all, 2x costs, ranked after 2x costs",q,s)
