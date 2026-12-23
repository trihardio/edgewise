import sys; sys.path.insert(0,"scripts/research/round20/review_onchain"); sys.dont_write_bytecode=True
from drain import *
coins,q,u=load(); s,r,f,ok=market(coins); rs=market(coins,"spot")[1]; okp=np.vstack([ok[:1],ok[:-1]])
a=np.where(okp,np.abs(r),0); a[:D.get_loc("2024-01-01")]=0
for k in np.argsort(-a.ravel())[:10]:
    d,c=np.unravel_index(k,a.shape); print(D[d].date(),coins[c],"perp",round(r[d,c],2),"spot",round(rs[d,c],2),"next days",r[d+1:d+3,c].round(2))
e=np.where(okp,np.abs(r-rs),0); e[:D.get_loc("2024-01-01")]=0; print("coin days with perp and spot return over 10 points apart",int((e>.1).sum()),"of",int(okp[D>="2024-01-01"].sum()))
V=versions(q,u,ok)
for nm,x in (("as is",r),("daily moves capped at +-50%",np.clip(r,-.5,.5))):
    for t in (5,45): print(nm,"best",t,st(chain(V,x,f,top=t)[0][0]))
