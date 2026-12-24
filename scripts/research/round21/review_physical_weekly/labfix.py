"""The lab's own farm procedure with one fault repaired: a share's return is taken against its last printed close, not lost after a day on which only the futures file has a row."""
import sys; from pathlib import Path
HERE=Path(__file__).parent; L=HERE.parent/"physical_weekly"; sys.dont_write_bytecode=True; sys.path.insert(0,str(L))
import numpy as np, pandas as pd, others as O
old=O.RS.copy(); C=O.PX[[c for c in O.PX if c.endswith("|Close")]].copy(); C.columns=[c.split("|")[0] for c in C]
new=C.apply(lambda s:s.dropna().pct_change()).clip(-.6,1.5)["1995":]; new=new[new.SPY.notna()]; m=~new.index.isin(old.index); print("sessions missing from the lab calendar",int(m.sum()),"first",list(new.index[m][:8].astype(str)),"last",list(new.index[m][-3:].astype(str))); print("SPY sum % on them",round(100*new.SPY[m].sum(),1),"MOS",round(100*new.MOS[m].sum(),1),"DE",round(100*new.DE[m].sum(),1))
O.RS=new; O.SD=new.index
import farm_book as FB
from farm_book import *
V=FB.versions(); Oo,pk=FB.pick(V); q=FB.fit(Oo); y=FB.pay(q); y2=FB.pay(q,2.); g=(q.abs()*(1+FB.BETA)).sum(axis=1)["2001":].mean()
z=FB.say("lab procedure, lost days given back",y,y2,g)
for nm,a in (("all, no choice",dict(share=1.)),): w=FB.fit(FB.pick(V,**a)[0]); FB.say(nm,FB.pay(w),FB.pay(w,2.))
# real positions: bills on the net money, each leg traded at its own size, 0.08% a side, 1% a year on whatever is short
rf=pd.read_parquet(HERE/"data/yf.parquet",columns=["Adj Close|^IRX"]).iloc[:,0]; rf.index=rf.index.astype("datetime64[ns]"); rf=(rf.ffill().shift(1)/100/252).reindex(FB.SD).ffill().fillna(0)
h=q.shift(2).fillna(0); be=FB.BETA.shift(2).fillna(0); spy=-(h*be).sum(axis=1); xb=FB.R+FB.BETA.mul(FB.RA.SPY,axis=0)
def real(k): return (h*xb.sub(rf,axis=0).fillna(0)).sum(axis=1)+spy*(FB.RA.SPY-rf).fillna(0)-k*(.0008*(h.diff().abs().sum(axis=1)+spy.diff().abs())+.01/252*(h.clip(upper=0).abs().sum(axis=1)+spy.clip(upper=0).abs())).fillna(0)
r1=real(1.); r2=real(2.); c=FB.say("and real legs, bills on net money",r1,r2); print("win rate months",round(100*(c.resample("ME").sum()>0).mean())); c.rename("ret").rename_axis("date").to_csv(HERE/"returns_farm_suppliers_corrected.csv")
f=SG["insp 26w"]; print("26-week signal, repaired data",{b:round(sr(live(go(f,R[[b]].set_axis(["x"],axis=1)))),2) for b in FAM})
rng=np.random.default_rng(11); sh=[]
for i in range(60):
    k=int(rng.integers(400,len(SD)-400)); VV={}
    for (b,s),_ in list(V.items())[i%2::2]:
        W=size(pd.Series(np.roll(SG[s].to_numpy(),k),SD).where(R[b].notna()).rename(b).to_frame(),ret=R[[b]]); VV[(b,s)]=(W.fillna(0),run(W,k=2.,ret=R[[b]],cost=CO[[b]],hold=HO[[b]]))
    sh.append(sr(live(FB.pay(FB.fit(FB.pick(VV)[0])))))
print("shifted signals, whole procedure, 60 times 50/95/100%",np.round(np.nanpercentile(sh,[50,95,100]),2))
