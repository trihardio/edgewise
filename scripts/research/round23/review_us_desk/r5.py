"""Row by row: the lab's weights and caps against mine."""
import sys,contextlib,io; from pathlib import Path; LABD=Path(__file__).resolve().parent.parent/"us_desk"; sys.path.insert(0,str(LABD)); sys.dont_write_bytecode=True
import acct as A_; from rdlib import *
R2=LABD.parents[1]; DVm=np.load(R2/"round19/us_factory/data/DV20.npy",mmap_mode="r"); E=cand(); d0=E.e0.values; d=np.maximum(d0,0); J=E.j.values; S={k:np.nan_to_num(E[k].values) for k in "zsg"}; hs=E.hsc.values
ok=(E.ok&(E.yr>=2014)).values&(d0>0)&np.isfinite(E.r1.values); w=weights(d,ok,S); adv=np.zeros(len(E)); u=np.flatnonzero(w>0); adv[u]=np.nan_to_num([DVm[d0[q]-1,J[q]] for q in u]); W=np.minimum(w,.001*adv/1e5)
E["w"],E["adv"],E["W"]=w,adv,W; L=E[E.w>0][["j","a0","a","e0","w","adv","W","r1","z","s","g"]]
import desk as D
rd=D.E_[D.E_.rd&D.fresh(D.E_.age,True)].copy(); rd["w"]=D.rdw(rd); m=L.merge(rd[rd.w>0][["j","a0","a","e0","w","dv20","eo"]],on=["j","a0","a"],how="outer",suffixes=("_l","_m"))
b=m.w_l.notna()&m.w_m.notna(); print("rows lab",len(L),"mine",int((rd.w>0).sum()),"both",int(b.sum())); x=m[b]; print("weights corr",x.w_l.corr(x.w_m).round(3),"sum lab",x.w_l.sum().round(1),"mine",x.w_m.sum().round(1),"adv ratio quantiles",(x.adv/x.dv20).quantile([.05,.25,.5,.75,.95]).round(2).tolist()); print("capped sum lab",x.W.sum().round(1),"mine",np.minimum(x.w_m,.001*x.dv20/1e5).sum().round(1))
print("by year ratio of adv",(x.adv/x.dv20).groupby(D.yr[x.e0_l.astype(int)]).median().round(2).to_dict()); print("sum of capped weights x return by year",(L.W*(L.r1-.0025)*100).groupby(D.yr[L.e0]).sum().round(1).to_dict())
print("spread of dv20 mine",x.dv20.quantile([.1,.5,.9]).tolist(),"lab",x.adv.quantile([.1,.5,.9]).tolist())
