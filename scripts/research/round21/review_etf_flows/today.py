import warnings; warnings.filterwarnings('ignore')
from rebuild import *
"""Picks for 2027 and the position they give on the last counted day, with every fund group."""
fl,oo,dt,rf,ix=setup(); P,N=paths(fl); Q=np.nan_to_num(lagpos(P)); b=rf.to_numpy()*dt
V=np.concatenate([ret(Q,oo[s].fillna(0).to_numpy(),b/dt,dt)-b[:,None] for s in ("QQQ","SPY")],1); m=(ix>="2008")&(ix<="2026-12-18")
for y,mm in ((2027,m),(2026,m&(ix.year<2026))):
    pick=np.argsort(-(V[mm].mean(0)/V[mm].std(0)))[:153]; g=pd.Series([N[i%768][0] for i in pick]); t=pick>=768
    print(y,"picks by fund group",g.value_counts().to_dict(),"on SPY",int(t.sum()),"| position after the count of",ix[-1].date(),"QQQ %.3f SPY %.3f"%(sum(P[-1,i] for i in pick if i<768)/153,sum(P[-1,i-768] for i in pick if i>=768)/153))
z=pd.DataFrame({g:score(fl[g],20) for g in fl}); print(z.tail(3).round(2).to_string())
