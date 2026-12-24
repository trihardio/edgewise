"""Whole procedure (216 versions, January pick of 20) on calendars moved by a random number of sessions inside each month. Same exposure, same month structure, wrong days."""
from rebuild import *
p,r,idx,cal,au=load(); rf=rf_daily(idx); S=signals(cal,au)[:len(idx)]; R=r.values; F=rf.values; m=idx.year>=2008
mon=idx.year*12+idx.month; st=np.r_[0,np.flatnonzero(np.diff(mon))+1,len(idx)]
def run(S,cost=.0005):
    V=ver_ret(S,R,F,cost=cost); w=target(S,pick(V,rf,idx),idx)
    q=np.where(w>0,w*R+(1-w)*F,w*R+(1+w)*F)-np.abs(np.diff(w,prepend=0))*cost+np.minimum(w,0)*.005/252
    e=(q-F)[m]; return e.mean()/e.std()*252**.5,((1+q[m]).prod()**(252/m.sum())-1)*100
for c in (.0005,0):
    real=run(S,c); rng=np.random.default_rng(1); o=[]
    for _ in range(300):
        T=np.empty_like(S)
        for a,b in zip(st[:-1],st[1:]): T[a:b]=np.roll(S[a:b],rng.integers(b-a),axis=0)
        o.append(run(T,c))
    o=np.array(o); print('cost',c,'real',np.round(real,2),'placebo median',np.median(o,0).round(2),'95th',np.percentile(o,95,0).round(2),'max',o.max(0).round(2),'share >= real',(o>=real).mean(0))
g=[]
for h in range(-10,11): g.append((h,round(run(np.roll(S,h,axis=0),0)[0],2)))
print('same shift for every month, gross Sharpe over bills',g)
