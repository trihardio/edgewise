"""Where does the switch have something to work on? The same states on five Jakarta assets; and the books' own returns by state of the market."""
from rg import *
F,Y,cash,idx=load(); S=pd.read_parquet(D/"states.parquet").astype(float); fam=pd.read_csv(D/"fam.csv",index_col=0).iloc[:,0]
A={"IHSG":(F.X.pct_change(),.006),"LQ45":(Y["_JKLQ45"].pct_change(fill_method=None).fillna(0),.006),"top45 EW":(F.bk,.002+float((F.bk_tick["2011":]).mean())),"next100 EW":(F.bs,.002+float((F.bs_tick["2011":]).mean()))}
for k,(r,c) in A.items():
    r=r.fillna(0); print("==",k,"side cost %",round(c*100,2),"autocorr 20d non-overlap",round(float((1+r["2011":]).resample("20D").prod().sub(1).autocorr()),2),"hold",met(r["2011":]),{y:v for y,v in yrs(r["2011":]).items()})
    ok=S["2011":].notna().mean()>.75; R=acct(S.loc[:,ok],r,cash,c); Z0=mets(acct(S.loc[:,ok],r,cash,0)["2011":]); M=mets(R["2011":]); X=R.sub(cash,axis=0); M["ex"]=X["2011":].mean()/R["2011":].std()*243**.5; M["e"]=X["2011":"2018"].mean()/R["2011":"2018"].std()*243**.5; M["l"]=X["2019":].mean()/R["2019":].std()*243**.5; M["sh0"]=Z0.sh
    print("median ex",round(M.ex.median(),2),"early/late corr",M.e.corr(M.l,"spearman").round(2)); print(M.sort_values("ex",ascending=False).head(5).round(2).to_string()); print(M.loc[["X>ma200","br50e1>0.4","br50e1>0.5","br50e10>0.5","X>ma50/200"]].round(2).to_string(header=False)); print(M.groupby(fam.reindex(M.index)).ex.median().round(2).to_dict())
