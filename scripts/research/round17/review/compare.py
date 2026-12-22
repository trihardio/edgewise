"""Rebuild the original's weights with its own code (read-only), then walk the gap to mine one difference at a time."""
import sys
from engine import *
R=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(R)); sys.dont_write_bytecode=True
import book as K, audit_book as A
B=K.Book(seal=None); W=A.ens(B)
def line(nm,x):
    i,o=stats(x,IS),stats(x,OOS); print(f"{nm:46s} IS {i['sharpe']:5.2f} {i['ret']:+7.1%} | OOS {o['sharpe']:5.2f} {o['ret']:+7.1%} dd {o['mdd']:.1%}")
x0=B.pnl(W); line("original, rerun",x0)
w=pd.read_parquet(C/"w.parquet"); line("mine, netted",pnl(w).net)
Wb=W.copy(); Wb.columns=[c.split(":")[1] for c in W.columns]; isb=[c.startswith("bybit") for c in W.columns]
print("bybit columns",sum(isb),"weight ever in them",float(W.loc[:,isb].abs().sum().sum()))
m=B.med.rank(axis=1,ascending=False); U=(m<=80)&(B.med>=2e6)&(B.F["age"]>=30); z=U.loc[:,isb].sum(axis=1); print("bybit coins taking a top-80 slot, mean/day: IS",round(z.loc[IS[0]:IS[1]].mean(),2),"OOS",round(z.loc[OOS[0]:].mean(),2))
Wo=Wb.loc[:,[not b for b in isb]].reindex(index=w.index,columns=w.columns).fillna(0)
line("original weights on my P&L",pnl(Wo).net)
c=pd.concat([x0,pnl(w).net],axis=1).loc[IS[0]:OOS[1]]; print("daily corr",round(c.corr().iloc[0,1],4),"mean abs weight gap per day",round((Wo-w).abs().sum(axis=1).loc[IS[0]:].mean(),3))
g=(c.iloc[:,1]-c.iloc[:,0]); print("largest daily gaps",[(str(i.date()),round(v,4)) for i,v in g.loc[g.abs().nlargest(6).index].items()])
E=B.P["open"]; hole=(E.isna()&E.ffill().notna()&E.bfill().notna()); Wh=W.shift(0).where(hole,0).abs().sum(axis=1); print("days with weight in a data hole",int((Wh>0).sum()),"max weight",round(Wh.max(),3), "holes in OOS", int((Wh.loc['2024':]>0).sum()))
B2=K.Book(seal=None); keep=[c for c in B2.med.columns if c.startswith("binance")]; B2.med.loc[:,isb]=np.nan; line("original, Bybit-only coins out of the ranking",B2.pnl(A.ens(B2)))
# matched shuffle test: ensemble against ensemble
rng=np.random.default_rng(7); sr=[]; k0={k:B.F[k] for k in A.FS}
for _ in range(12):
    p=rng.permutation(W.shape[1])
    for k in A.FS: B.F[k]=pd.DataFrame(k0[k].to_numpy()[:,p],k0[k].index,k0[k].columns)
    q=A.ens(B); y=B.pnl(q); sr.append((stats(y,IS)["sharpe"],stats(y,OOS)["sharpe"],(q.loc[IS[0]:IS[1]]!=0).sum(axis=1).mean()))
sr=np.array(sr); print("shuffled, ensemble (n=12): IS mean/max",sr[:,0].mean().round(2),sr[:,0].max().round(2),"OOS",sr[:,1].mean().round(2),sr[:,1].max().round(2),"names held IS",sr[:,2].mean().round(0),"real",(W.loc[IS[0]:IS[1]]!=0).sum(axis=1).mean().round(0))
