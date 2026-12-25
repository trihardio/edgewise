"""Timing details: results releases that came after the decision; reports accepted close to the limits; days of the week; halves; the RD picks against ordinary reports of the same day."""
from r6 import *
import duckdb
fd,rd,se=pack(); a=rd[(rd.w>0)&(yr[rd.e0]>=2016)].copy(); a["cw"]=np.minimum(a.w,.001*a.dv20.fillna(0)/1e5); a["r"]=1/a.eo-1
k=duckdb.sql(f"select j,et from '{R}/round20/us_text/data/k8.parquet' where items like '%2.02%'").df(); et=k.et.values.astype("datetime64[s]"); d=et.astype("datetime64[D]"); mn=(et-d).astype(int)/60; i=np.searchsorted(days,d); key=pd.Series(mn,index=pd.MultiIndex.from_arrays([k.j.values.astype(int),i])).groupby(level=[0,1]).min()
u=a[a.age==0]; q=key.reindex(pd.MultiIndex.from_arrays([u.j.values,u.e0.values])).values; print("RD trades",len(a),"with results first tradable the same day",len(u),"of them release accepted 09:00 to 09:30",int(((q>=540)&(q<570)).sum()))
late=np.zeros(len(a),bool); late[np.flatnonzero(a.age.values==0)]=(q>=540)&(q<570); x=rd.copy(); x.loc[a.index[late],["w"]]=0; st("DESK without those",run(fd,x,se,hedge=HL))
for lo,hi in ((0,420),(420,510),(510,541),(955,1050),(1050,1440)): v=a[(a.mn>=lo)&(a.mn<hi)]; print(f"accepted minute {lo}-{hi}: n {len(v)} open to close {100*v.r.mean():+.2f}%")
print("by age",(100*a.r).groupby(a.age.clip(upper=9)).agg(["size","mean"]).round(2).T.to_string())
e=rd[(yr[rd.e0]>=2016)]; r=1/e.eo-1-(1/iwo[e.e0]-1); b=pd.cut(e.z,[0,.5,.8,.9,.95,.98,1]); print("over IWM by z band",(100*r).groupby(b,observed=True).agg(["size","mean","median"]).round(2).T.to_string())
s=se[(yr[se.e0]>=2016)]; r=s.y1-iwm[s.e0+1]; b=pd.cut(s.z,[0,.5,.8,.9,.95,.98,1]); print("sessions, next close over IWM",(100*r).groupby(b,observed=True).agg(["size","mean","median"]).round(2).T.to_string())
