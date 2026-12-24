import warnings; warnings.filterwarnings('ignore')
from rebuild import *
"""Slides: every rule path moved against the market by the same random number of days, the January choice repeated."""
fl,oo,dt,rf,ix=setup(); b=rf.to_numpy()*dt; m=(ix>="2011-01-01")&(ix<="2026-12-18"); X=(oo.fillna(0).to_numpy()-b[:,None])[m]
P,_=paths(fl); k0=130; Q0=np.nan_to_num(lagpos(P))[k0:]; rng=np.random.default_rng(7); n=Q0.shape[1]; out=[]
def one(Q):
    V=np.concatenate([ret(Q,oo[s].fillna(0).to_numpy(),b/dt,dt)-b[:,None] for s in ("QQQ","SPY")],1).astype("float32"); W=roll(V,None,ix,153); q,s=(W[:,:n]*Q).sum(1),(W[:,n:]*Q).sum(1)
    r=(book(q,s,oo,dt,rf)-b)[m]; B,T=ols(r,X); return B[0],T[0],r.mean()/r.std()*252**.5
Z=np.zeros((k0,n),"float32"); o=one(np.r_[Z,Q0])
for i in range(150): out.append(one(np.r_[Z,np.roll(Q0,int(rng.integers(250,len(Q0)-250)),axis=0)]))
a=np.array(out); print("real alpha t sharpe",np.round(o,2),"| 150 slides beat it",(a>=np.array(o)).mean(0).round(3),"| slides 5/50/95",np.percentile(a,[5,50,95],axis=0).round(2).tolist())
