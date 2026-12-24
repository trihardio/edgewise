"""Closing figures: Thrown Out rebuild at equal swings, and Notice Night with PDD allowed only from mid 2020 (before that few of its shares were depositary shares)."""
from own import *
from thrown import stats
import sys
q=bars("QQQ").c.reindex(CAL).pct_change().fillna(0); b=bars("BIL").c.reindex(CAL).pct_change().fillna(0)
for f in ("returns_thrown_out_rebuild.csv","returns_thrown_out_no_choice.csv"):
    r=pd.read_csv(D.parent/f,index_col=0,parse_dates=True).ret; Q_,B_=q[r.index],b[r.index]; k=r.std()/Q_.std(); s=B_+k*(Q_-B_); beta=np.cov(r-B_,Q_-B_)[0,1]/np.var(Q_-B_); al=(r-B_)-beta*(Q_-B_); print(f,{a:round(float(v),2) for a,v in stats(r).items()},"QQQ same swings %.1f"%stats(s)["cagr"],"beta %.2f alpha %.1f t %.2f"%(beta,al.mean()*25200,al.mean()/al.std()*len(al)**.5),"days green %.0f%% months green %.0f%%"%(100*(r>0).mean(),100*((1+r).groupby(r.index.to_period("M")).prod()>1).mean()))
lp=labpicks(); x=lp[~((lp.t=="PDD")&(lp.me<"2020-06"))&~lp.t.isin(["AZN"])].copy(); x["rk"]=x.groupby("me").cumcount()+1; c,_,_=chain(x,decs(["AZN"]),"PDD only from July 2020, ARM kept, no AZN"); print((100*c.groupby(c.index.str[:4]).sum()).round(1).to_dict())
y=rerank(lp,["PDD","ARM","AZN"]); y=y[~((y.t=="DXCM")&(y.next=="2020-02-14"))]; chain(y,decs(["PDD","ARM","AZN"]),"no ADS, without DexCom's earnings night")
print("QQQ that night",{d:round(100*float(QN[pd.Timestamp(d)]),1) for d in ("2025-05-12","2020-08-17","2024-05-13","2020-02-14")},"last day",CAL[-1].date())
