import warnings; warnings.filterwarnings('ignore')
from rebuild import *
fl,oo,dt,rf,ix=setup(); b=rf.to_numpy()*dt; m=(ix>="2011-01-01")&(ix<="2026-12-18"); X=oo.fillna(0).to_numpy()-b[:,None]; Xm=X[m]
def rep(t,q,s,X2=None):
    r=book(q,s,oo,dt,rf); g=pd.Series(r,ix)[m]; a=stats(g,pd.Series(b,ix)); B,T=ols((r-b)[m],Xm if X2 is None else np.c_[Xm,X2]); i=ix[m]<"2017"; h=~i
    B1,T1=ols((r-b)[m][i],Xm[i]); B2,T2=ols((r-b)[m][h],Xm[h]); print(f"{t:34} cagr {a['cagr']:.1f} sh {a['sharpe']:.2f} dd {a['dd']:.0f} avg {(q+s)[m].mean():.2f} alpha {B[0]:.1f} t {T[0]:.2f} | to 2016 {B1[0]:.1f} t {T1[0]:.1f} | since 2017 {B2[0]:.1f} t {T2[0]:.1f}",flush=True); return r
V,W,Q,q,s,N=build(fl,oo,dt,rf,ix); r0=rep("clock",q,s)
for top in (1,15,76,384,1536):
    w=roll(V,None,ix,top); n=Q.shape[1]; rep(f"top {top}",(w[:,:n]*Q).sum(1),(w[:,n:]*Q).sum(1))
for win in (120,250,750,1000,2500): _,_,_,a,c,_=build(fl,oo,dt,rf,ix,win=win); rep(f"z window {win}",a,c)
_,_,_,a,c,_=build(fl,oo,dt,rf,ix,spans=(3,15,30,60)); rep("spans 3 15 30 60",a,c)
_,_,_,a,c,_=build(fl,oo,dt,rf,ix,ks=(0.,.75,1.5)); rep("limits 0 .75 1.5",a,c)
# direction not given: the same 768 rules turned round are offered too
P2,_=paths(fl,mirror=True); Q2=np.concatenate([Q,np.nan_to_num(lagpos(P2))],1); VV=np.concatenate([ret(Q2,oo[k].fillna(0).to_numpy(),b/dt,dt)-b[:,None] for k in ("QQQ","SPY")],1).astype("float32")
w=roll(VV,None,ix,307); n=Q2.shape[1]; a,c=(w[:,:n]*Q2).sum(1),(w[:,n:]*Q2).sum(1); rep("both directions offered",a,c); sh=w.reshape(len(ix),2,2,-1).sum((1,3)); print("   share of picks that fade, by year",{y:round(float(sh[ix.year==y][0,0]),2) for y in range(2011,2027)})
del V,VV,Q2,P2
# controls: the same rule driven by price (dip buying) and by volatility
o=market().reindex(ix); pr=pd.DataFrame({k:np.log(o[k]).diff() for k in o}); vl=pd.DataFrame({k:-(pr[k].abs()) for k in o})
C=[]
for nm,z in (("price dip rule",pr),("price trend rule",-pr),("calm rule",-vl)):
    _,_,_,a,c,_=build(z,oo,dt,rf,ix); C.append((rep(nm,a,c)-b)[m])
r=(r0-b)[m]
for k,nm in enumerate(("dip","trend","calm")): B,T=ols(r,np.c_[Xm,C[k]]); print("clock beyond market and",nm,"alpha %.1f t %.2f load %.2f"%(B[0],T[0],B[-1]))
B,T=ols(r,np.c_[Xm,np.array(C).T]); print("beyond market and all three alpha %.1f t %.2f"%(B[0],T[0]))
x=pd.Series(r0,ix)[m]; mk=Xm.mean(1); res=r-np.c_[np.ones(len(Xm)),Xm]@np.linalg.lstsq(np.c_[np.ones(len(Xm)),Xm],r,rcond=None)[0]+ols(r,Xm)[0][0]/25200
yy=pd.Series(res,ix[m]); print("beyond market by year %",(yy.groupby(yy.index.year).sum()*100).round(1).to_dict())
# month blocks: how often is the mean of the beyond-market part zero or less
g=yy.groupby([yy.index.year,yy.index.month]).sum().to_numpy(); rng=np.random.default_rng(0); L=6; K=len(g)//L+1; z=np.array([g[(rng.integers(0,len(g)-L,K)[:,None]+np.arange(L)).ravel()].mean() for _ in range(5000)]); print("6-month block bootstrap: share <=0 %.3f"%(z<=0).mean(), "best 6 months of",len(g),"carry %.0f%% of the sum"%(100*np.sort(g)[-6:].sum()/g.sum()))
