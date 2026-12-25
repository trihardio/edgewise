from desk import *
L=pd.read_csv(H.parent/"us_desk/returns_us_desk_without_engine.csv"); print(L.head(2).to_string(),len(L)); lab=pd.Series(L.iloc[:,1].values,pd.to_datetime(L.iloc[:,0]).values.astype("datetime64[D]")).reindex(days).fillna(0).values; st("lab file",lab)
fd=fdlots(False); rd=E_[E_.rd&fresh(E_.age,False)].copy(); rd["w"]=rdw(rd); se=E_[E_.se&fresh(E_.age,False)].copy(); se["w"]=rdw(se)
print("sum of weights a day: mean, 90%, max",rd.groupby("e0").w.sum().describe(percentiles=[.5,.9]).round(3).tolist())
for n,mg in (("100/30/50",(1,.3,.5)),("50/30/50",(.5,.3,.5)),("100/0/0",(1,0,.01)),("none",(0,0,.01))):
    a,i=run(fd,mg=mg,full=True); st("FD "+n,a); q=i["inv"][yr>=2016]; print("   inv mean %.2f 90%% %.2f max %.2f skipped"%(q.mean(),np.quantile(q,.9),q.max()),i["skipped"]); b,i=run(fd,rd,se,mg=mg,full=True); st("desk "+n,b); print("   n",i["n"],"mean RD money on its days",i["rdm"][i["rdm"]>0].mean().round(3),"RD sum by yr",[round(100*i["rd"][yr==y].sum(),1) for y in range(2016,2027)],"sess",[round(100*i["se"][yr==y].sum(),1) for y in range(2016,2027)]); print("   corr with lab",np.corrcoef(b[yr>=2016],lab[yr>=2016])[0,1].round(3))
