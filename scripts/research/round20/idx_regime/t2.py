"""First look: every state as a switch on the existing books, and on EIDO (long/flat, long/short)."""
from rg import *
F,Y,cash,idx=load(); S=pd.read_parquet(D/"states.parquet").astype(float); fam=pd.read_csv(D/"fam.csv",index_col=0).iloc[:,0]
B=books(idx); b4=B[["leaders","neural","trend","rescue"]]["2011":].fillna(0); mix=b4.mean(axis=1)
def sw(w,b,lag=2,off=0.,side=BOOKSIDE):
    p=(off+(1-off)*w).shift(lag); p=p.loc[b.index].fillna(1); return p.mul(b,axis=0)+(1-p).mul(cash.loc[b.index],axis=0)-p.diff().abs().fillna(0)*side
def tab(b,tag,a,z):
    b=b[a:z]; m0=met(b); R=sw(S,b); ok=S[a:z].notna().mean()>.75; M=mets(R.loc[:,ok]); M["cal"]=M.cagr/M.dd; M["on"]=S[a:z].mean(); M["sw"]=S[a:z].diff().abs().sum()/(len(b)/243); M["fam"]=fam
    print(f"== {tag} {a}-{z} base",m0,"cal",round(m0['cagr']/m0['dd'],2),"| beats base: Sharpe",int((M.sh>m0['sh']).sum()),"calmar",int((M.cal>m0['cagr']/m0['dd']).sum()),"of",len(M)); return M
A=tab(mix,"mix4","2011","2026"); print(A.sort_values("sh",ascending=False).head(14).round(2).to_string()); print(A.sort_values("cal",ascending=False).head(8).round(2).to_string())
print(A.groupby("fam")[["cagr","sh","dd","cal"]].median().round(2).T.to_string())
e=tab(mix,"mix4","2011","2018"); l=tab(mix,"mix4","2019","2026"); print("rank corr of Sharpe early/late",e.sh.corr(l.sh,"spearman").round(2),"calmar",e.cal.corr(l.cal,"spearman").round(2)); e.join(l,rsuffix="_l").to_csv(D/"sw_table.csv")
for k in ("X>ma200","br50e1>0.4","br50e1>0.5","br50e10>0.5","X>ma50/200"): print(k,met(sw(S[k],mix)),"half:",met(sw(S[k],mix,off=.5)))
