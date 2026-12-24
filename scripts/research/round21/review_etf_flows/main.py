import warnings; warnings.filterwarnings('ignore')
from rebuild import *
import pyarrow.parquet as pq
print([c for c in pq.read_schema(L/"data/real_close.parquet").names]); print(pq.read_schema(R/"round19/us_leverage/data/fred.parquet").names)
fl,oo,dt,rf,ix=setup(); V,W,Q,q,s,N=build(fl,oo,dt,rf,ix)
miss=fl.index[fl["index"].isna()&(fl.index>"2006-07-01")]; print("missing flow days",[str(x.date()) for x in miss]); print("flow days",fl.count().to_dict(),"first",fl.dropna().index[0].date(),"last bar",ix[-1].date(),"rf",round(rf.iloc[-1],4))
b=pd.Series(rf.to_numpy()*dt,ix); m=(ix>="2011-01-01")&(ix<="2026-12-18"); I=ix[m]
r=pd.Series(book(q,s,oo,dt,rf),ix)[m]; np.savez_compressed(H/"data/reb.npz",q=q,s=s,r=book(q,s,oo,dt,rf)); 
st=lambda r:{k:round(float(v),2) for k,v in stats(r,b).items()}
yr=lambda r:" ".join(f"{y}:{100*((1+g).prod()-1):.1f}" for y,g in r.groupby(r.index.year))
print("REBUILD",st(r)); print(yr(r)); print("avg q %.2f s %.2f max %.2f turn/yr %.1f"%(q[m].mean(),s[m].mean(),(q+s)[m].max(),(np.abs(np.diff(q))+np.abs(np.diff(s))).sum()/16/1))
L0=pd.read_csv(L/"returns_crowd_clock.csv",parse_dates=[0],index_col=0).iloc[:,0]; print("LAB",st(L0),"corr same day %.4f prev %.4f next %.4f"%tuple(pd.concat([L0,r.shift(k)],axis=1).corr().iloc[0,1] for k in (0,1,-1))); print(yr(L0))
Z=oo.fillna(0)[m]; ex=(r-b[m]).to_numpy(); X=(Z.sub(b[m],axis=0)).to_numpy()
def al(ex,X,t): B,T=ols(ex,X); print(f"{t}: alpha {B[0]:.1f} t {T[0]:.2f} betas {np.round(B[1:],2)}")
al(ex,X.mean(1,keepdims=True),"50/50 market"); al(ex,X,"QQQ and SPY"); al(ex,X[:,:1],"QQQ only")
stat=pd.Series(book(np.full(len(ix),q[m].mean()),np.full(len(ix),s[m].mean()),oo,dt,rf),ix)[m]; print("own average mix held",st(stat))
for nm,w in (("50/50",(.5,.5)),("QQQ",(1,0)),("own mix",(q[m].mean(),s[m].mean()))):
    g=pd.Series(book(np.full(len(ix),w[0]),np.full(len(ix),w[1]),oo,dt,rf),ix)[m]; k=r.std()/g.std(); h=pd.Series(book(np.full(len(ix),w[0]*k),np.full(len(ix),w[1]*k),oo,dt,rf),ix)[m]; print("held at same swings",nm,"x%.2f"%k,st(h))
    if nm!="50/50": print("   ",yr(h))
for c in (1e-3,): print("2x costs",st(pd.Series(book(q,s,oo,dt,rf,c),ix)[m]))
for d in (1,2,5):
    q2,s2=(np.r_[np.zeros(d),a[:-d]] for a in (q,s)); g=pd.Series(book(q2,s2,oo,dt,rf),ix)[m]; print("late",d,st(g)); al((g-b[m]).to_numpy(),X,"  QQQ and SPY")
by=(1+r).groupby(r.index.year).prod()
print("without best year",round(100*(by.drop(by.idxmax()).prod()**(1/(len(by)-1.03))-1),1),"without best two",round(100*(by.sort_values()[:-2].prod()**(1/(len(by)-2.03))-1),1))
for a,z in (("2011","2016"),("2017","2026"),("2020","2026"),("2024","2026")):
    k=(I>=a)&(I<=z+"-12-31"); print(a,z,st(r[k]),"QQQ/SPY 50/50 held",st(Z[k].mean(axis=1))); al(ex[k],X[k],"  QQQ and SPY")
pd.DataFrame({"date":I,"ret":r.to_numpy()}).to_csv(H/"data/rebuild_returns.csv",index=False)
