"""Self-check: trade marks add up to trade P&L; cutting the bars at a random day never changes an earlier entry or a finished trade."""
from sigs import *
D=Data(); keys=[k for k in list(D.coins)[::29]]; D.coins={k:D.coins[k] for k in keys}; t=table(D); T,M=rule(D,t)
assert np.allclose(np.bincount(M[:,0].astype(int),M[:,2],len(T)),T.pnl)
full=D.coins; n=0
for cut in (18900,19500,20100,20400):
    D.coins={k:(np.array(a[a[:,0]<cut*24]),{d:i for d,i in at.items() if d<cut},c) for k,(a,at,c) in full.items() if (a[:,0]<cut*24).sum()>150}
    T2,_=rule(D,table(D)); A=T[T.d1<cut-1].set_index(["key","d0"]).pnl; B=T2[T2.d1<cut-1].set_index(["key","d0"]).pnl; j=pd.concat([A,B],axis=1); assert j.notna().all().all() and np.allclose(j.iloc[:,0],j.iloc[:,1]),cut; n+=len(j)
print("ok",len(T),"trades,",n,"compared after truncation")
