"""Design look 5: one ridge / small tree model on all intraday facts at once, trained on earlier years only."""
import csv, sys, warnings, numpy as np, pandas as pd
warnings.filterwarnings("ignore")
try:
    import lightgbm as lgb
except ImportError:
    lgb=None
from lib import G, ROOT, B0
from nb import P, pnl, sh
END=sys.argv[1] if len(sys.argv)>1 else "2023-01-01"
W=csv.writer(open("trials.csv","a",newline=""))
ps={k:P(G(k,None,END)) for k in ("NQ","ES")}
vix=pd.read_parquet(ROOT/"scripts/research/round21/index_options/data/panel.parquet",columns=["VIX","VIX9D","VIX3M"]); vix.index=pd.DatetimeIndex(vix.index).tz_localize(None).normalize()
CH=list(range(5,72,6))                                  # 10:00 ... 15:30
class Ridge:
    def __init__(self,alpha): self.a=alpha
    def fit(self,X,y): X=X.to_numpy(); self.w=np.linalg.solve(X.T@X+self.a*np.eye(X.shape[1]),X.T@(y-y.mean())); self.m=y.mean(); return self
    def predict(self,X): return X.to_numpy()@self.w+self.m
MODELS=[("ridge",lambda:Ridge(3000)),("ridge30k",lambda:Ridge(30000))]
if lgb: MODELS.append(("trees",lambda:lgb.LGBMRegressor(max_depth=3,num_leaves=7,learning_rate=.03,n_estimators=120,min_child_samples=600,reg_lambda=50,verbose=-1,n_jobs=2)))
def feats(p,j,o=0):
    j=j+o; s=p.sig[:,j]; s1=p.sig[:,-1]; x=p.x[:,j]; g=p.g
    h=np.nanmax(p.hi[:,:j+1],1); l=np.nanmin(p.lo[:,:j+1],1)
    onh=np.nanmax(g.high[:,:B0],1); onl=np.nanmin(g.low[:,:B0],1)
    f=dict(day=(x/p.Cp-1)/s1, open=(x/p.O-1)/s, vw=(x/p.vw[:,j]-1)/s, gap=p.gap/s1, last30=(x/p.x[:,max(j-6,0)]-1)/s, last10=(x/p.x[:,max(j-2,0)]-1)/s,
      loc=(x-l)/np.maximum(h-l,1e-9)-.5, onloc=(x-(onh+onl)/2)/np.maximum(onh-onl,1e-9), range=(h/l-1)/s)
    pr=np.r_[np.nan,(p.x[:,-1]/p.Cp-1)[:-1]]/s1; late=np.r_[np.nan,(p.x[:,-1]/p.x[:,65]-1)[:-1]]/s1
    f.update(prev=pr,late=late,p5=(p.O/np.r_[np.full(5,np.nan),p.x[:-5,-1]]-1)/s1/2.2)
    v=vix.reindex(p.days,method="ffill").shift(1); f.update(vix=np.log(v.VIX.to_numpy()/18),ts=(v.VIX9D/v.VIX3M-1).to_numpy())
    f=pd.DataFrame(f).clip(-4,4)
    for c in ("open","vw","day"): f[c+"_t"]=f[c]*(j/77-.5); f[c+"_v"]=f[c]*f.vix; f[c+"_r"]=f[c]*(f.range-2)
    for c in ("open","prev"): f[c+"_abs"]=f[c].abs()
    f["brk"]=np.sign(f.open)*np.maximum(f.open.abs()-1,0)
    f["t"]=j/77; return f
def panel(o=0):
    out=[]
    for j in CH:
        A={k:feats(p,j,o) for k,p in ps.items()}
        for k,p in ps.items():
            q=A[k].copy(); b=A["ES" if k=="NQ" else "NQ"]; q["oth"]=b.open; q["div"]=q.open-b.open; q["nq"]=float(k=="NQ")
            rem=p.sig[:,-1]*np.sqrt((78-j-o)/78)
            q["y"]=((p.fill[:,78]/p.fill[:,j+o+1]-1)/rem).clip(-4,4); q["rem"]=rem; q["day_"]=p.days; q["k"]=k; q["j"]=j+o; out.append(q)
    return pd.concat(out).dropna().reset_index(drop=True)
if __name__=="__main__":
    D=panel(); X=[c for c in D if c not in ("y","rem","day_","k","j")]; yr=D.day_.dt.year
    for nm,mk in MODELS:
        pr=np.full(len(D),np.nan)
        for y in range(2019,int(END[:4])):
            a,b=(yr<y).to_numpy(),(yr==y).to_numpy(); mu,sd=D.loc[a,X].mean(),D.loc[a,X].std()
            m=mk().fit((D.loc[a,X]-mu)/sd,D.loc[a,"y"]-0*D.loc[a,"y"].mean()); pr[b]=m.predict((D.loc[b,X]-mu)/sd)-D.loc[a,"y"].mean()
        D["pr"]=pr; T=D.dropna(subset=["pr"])
        ic=T.groupby("k").apply(lambda q:np.corrcoef(q.pr,q.y)[0,1])
        res=[]
        for k,p in ps.items():
            q=T[T.k==k]; pos=np.zeros((len(p.days),78)); i=p.days.get_indexer(q.day_)
            for thr in (0,):
                for j in CH:
                    m=(q.j==j).to_numpy(); v=np.clip(q.pr[m]/.1,-1,1); 
                    for jj in range(j,min(j+6,77)): pos[i[m],jj]=v
                g,c=pnl(p,pos); r=(g-c)["2019":]; res.append(f"{k} ic {ic[k]:.3f} gross {sh(g['2019':]):.2f} net {sh(r):.2f} "+" ".join(f"{sh(z):.1f}" for _,z in r.groupby(r.index.year)))
                W.writerow(["ml",f"{nm} {k}",round(sh(g['2019':]),3),round(sh(r),3),1])
        print(nm," | ".join(res))
