"""Is refitting the weights luck? 40 books with random positive weights on the same 17 facts, 20 names, keep 4, bought on publication, against the refitted weights and round 20's mix."""
from sim import *; import pickle
d=load(); W0=pickle.load(open(H/'data/learn2_w.pkl','rb')); rng=np.random.default_rng(7); mw=np.array([1/6 if k in('sue','rec','acc1','yoy','ep','mom6') else 0 for k in FL]); u=lambda v:v/np.linalg.norm(v); rw={f'r{i}':rng.exponential(size=len(FL)) for i in range(40)}
W={Y:{**W0[Y],'blend':u(W0[Y]['fm'])+u(mw),**rw} for Y in W0 if W0[Y]}; ks=('mix','fm','pos','blend')+tuple(rw); o=orders(d,None,speed=True,kinds=ks,W=W,top=90); S={k:stat(np.where(d.y>=2015,book(d,o[k],20,4),np.nan)) for k in ks}
for k in ks[:4]: print(k,'%.1f/%.2f/%.0f'%S[k],'random weights with a higher Sharpe %d of 40, higher return %d of 40'%(sum(S[r][1]>S[k][1] for r in rw),sum(S[r][0]>S[k][0] for r in rw)))
z=np.array([S[r] for r in rw]); print('random weights: return mean %.1f best %.1f | Sharpe mean %.2f best %.2f'%(z[:,0].mean(),z[:,0].max(),z[:,1].mean(),z[:,1].max()))
