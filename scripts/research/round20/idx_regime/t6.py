from rg import *
n=sys.argv[1] if len(sys.argv)>1 else "10"
R=pd.read_parquet(D/f"gate1_{n}_ret.parquet").astype(float); I=pd.read_parquet(D/f"gate1_{n}_inv.parquet").astype(float); fam=pd.read_csv(D/"fam.csv",index_col=0).iloc[:,0]; S=pd.read_parquet(D/"states.parquet").reindex(R.index)
def tab(a,b):
    x=R[a:b]; ok=[c for c in x if c in("none","br4") or S[c][a:b].notna().mean()>.75]; M=mets(x[ok]); M["cal"]=M.cagr/M.dd; M["inv"]=I[a:b][ok].mean(); return M
A,E,L=tab("2011","2026"),tab("2008","2016"),tab("2017","2026"); A["e"]=E.sh; A["l"]=L.sh; A["fam"]=fam
print("base\n",A.loc[["none","br4","X>ma200","br50e1>0.5","br50e10>0.5"]].round(2).to_string()); print("better than br4: Sharpe",int((A.sh>A.sh["br4"]).sum()),"of",len(A),"; than none",int((A.sh>A.sh["none"]).sum()),"early/late corr",A.e.corr(A.l,"spearman").round(2))
print(A.sort_values("sh",ascending=False).head(18).round(2).to_string()); print(A.groupby("fam")[["cagr","sh","dd","inv"]].median().round(2).T.to_string())
