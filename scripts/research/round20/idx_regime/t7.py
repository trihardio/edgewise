"""Return of the four-book mix when each state is on and when it is off, no costs, state known two closes earlier. A switch can only help when the off days are bad."""
from rg import *
F,Y,cash,idx=load(); S=pd.read_parquet(D/"states.parquet").astype(float); fam=pd.read_csv(D/"fam.csv",index_col=0).iloc[:,0]; B=books(idx)
b=B[["leaders","neural","trend","rescue"]]["2011":].fillna(0).mean(axis=1); W=S.shift(2).loc[b.index]; sh=lambda x:x.mean()/x.std()*243**.5
o=[]
for k in W:
    w=W[k]; a,z=b[w==1],b[w==0]
    if len(a)+len(z)<.75*len(b) or min(len(a),len(z))<250: continue
    e=b.index<"2019"; o.append((k,len(z)/(len(a)+len(z)),a.mean()*24300,z.mean()*24300,sh(a),sh(z),sh(b[(w==0)&e]),sh(b[(w==0)&~e]),(z.mean()-a.mean())/np.sqrt(z.var()/len(z)+a.var()/len(a))))
T=pd.DataFrame(o,columns="k off_share on_yr off_yr on_sh off_sh off_e off_l t".split()).set_index("k"); T["fam"]=fam
print("states",len(T),"off-days mean below zero:",int((T.off_yr<0).sum()),"off Sharpe<0.5:",int((T.off_sh<.5).sum()),"median on/off a year %",T.on_yr.median().round(1),T.off_yr.median().round(1))
print(T.sort_values("off_sh").head(16).round(2).to_string()); print(T.groupby("fam")[["on_yr","off_yr","on_sh","off_sh"]].median().round(2).T.to_string())
# features in fifths (ranks against the past three years)
q=lambda s:s.rolling(750,min_periods=300).rank(pct=True)
G={"br50":F.br50,"br50e10":F.br50.ewm(span=10).mean(),"br200":F.br200,"rv20":F.X.pct_change().rolling(20).std(),"crash20":F.crash.rolling(20).mean(),"disp20":F.disp.rolling(20).mean(),"corr":F["corr"],"IDR60":Y.IDR.pct_change(60),"ID10_60":Y.ID10.diff(60),"VIX":Y["_VIX"],"EEM60":Y.EEM.pct_change(60),"val":F.val.rolling(20).mean()/F.val.rolling(250).mean(),"book20":(1+b).rolling(20).apply(np.prod,raw=True)-1,"bookvol":b.rolling(20).std(),"X5":F.X.pct_change(5),"coal60":Y.ARLP.pct_change(60)}
print("mix, % a year / Sharpe in fifths of each measure (1 = lowest)")
for k,s in G.items():
    c=np.ceil(q(s.reindex(idx)).shift(2).loc[b.index]*5); print(f"{k:9s}"," ".join(f"{b[c==i].mean()*24300:6.0f}/{sh(b[c==i]):4.1f}" for i in range(1,6)))
