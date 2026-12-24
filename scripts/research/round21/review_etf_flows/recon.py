import warnings; warnings.filterwarnings('ignore')
from rebuild import *
fl,oo,dt,rf,ix=setup(); P,N=paths(fl); LW=pd.read_pickle(L/"data/clockW.pkl"); w=pd.read_pickle(L/"data/clock_w.pkl"); LB=pd.read_pickle(L/"data/clockB.pkl")
P=pd.DataFrame(P,ix).reindex(LW.index); D=(P.to_numpy()-LW.iloc[:,:768].to_numpy()); print("same order",N[5],LW.columns[5]); gg=np.array([n[0] for n in N])
for g in ("index","stock","ndx","spx"): d=np.abs(D[:,gg==g]); print(g,"share of version-days that differ",round(float(np.nanmean(d>1e-4)),4),"mean gap",round(float(np.nanmean(d)),4))
d=pd.Series(np.nanmean(np.abs(D),1),LW.index); print("by year",d.groupby(d.index.year).mean().round(3).to_dict()); print(d.nlargest(8).round(2).to_dict())
p=pd.read_pickle(L/"data/panel.pkl"); IX=LW.index
for g,k in (("ndx","NDX"),("spx","SPX")):
    lf=(p["flow"][[k]].reindex(ix).sum(axis=1)/p["gross"][[k]].reindex(ix).shift(1).sum(axis=1)); e=(lf-fl[g]).abs(); print(g,"flow gap max",e.max(),"days >1e-4",(e>1e-4).sum(),e.nlargest(6).round(4).to_dict(),"nan lab",int(lf.isna().sum()),"nan mine",[str(x.date()) for x in fl.index[fl[g].isna()]][-8:])
z=np.load(H/"data/reb.npz"); q=pd.Series(z["q"],ix).shift(-1).reindex(w.index); s=pd.Series(z["s"],ix).shift(-1).reindex(w.index); print("held QQQ gap",(q-w.NDX).abs().groupby(w.index.year).mean().round(3).to_dict()); print("lab avg",w.mean().round(3).to_dict(),w.sum(axis=1).max())
# lab positions through my money code
a,c=(w[k].shift(1).reindex(ix).fillna(0).to_numpy() for k in ("NDX","SPX")); m=(ix>="2011-01-01")&(ix<="2026-12-18"); r=pd.Series(book(a,c,oo,dt,rf),ix)[m]; print("lab positions, my money",{k:round(float(v),2) for k,v in stats(r,pd.Series(rf.to_numpy()*dt,ix)).items()})
# lab paths, my yearly choice
Q=np.nan_to_num(lagpos(LW.iloc[:,:768].reindex(ix).to_numpy("float32"))); b=rf.to_numpy()*dt
V=np.concatenate([ret(Q,oo[k].fillna(0).to_numpy(),b/dt,dt)-b[:,None] for k in ("QQQ","SPY")],1).astype("float32"); W=roll(V,None,ix,153); a,c=(W[:,:768]*Q).sum(1),(W[:,768:]*Q).sum(1); r=pd.Series(book(a,c,oo,dt,rf),ix)[m]; print("lab paths, my choice",{k:round(float(v),2) for k,v in stats(r,pd.Series(b,ix)).items()})
