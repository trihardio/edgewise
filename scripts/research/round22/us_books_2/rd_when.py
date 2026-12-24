"""Which rows of rd_min.parquet could be bought at that opening? Only reports accepted before 09:20 New York of the buying day. rd_min.py forgot this: reports accepted during the day were in it with their whole day's move. Writes the flag 'pre'."""
from us import *
import fd
L,_=fd.load(); n=160810; I=np.maximum(L["i"],0); et=np.full(len(I),np.datetime64("NaT"),"datetime64[ns]"); et[:n]=pd.to_datetime(pd.read_parquet(RR/"round21/filing_drift_2/data/times.parquet").et).values[:n]; lim=days[I].astype("datetime64[ns]")+np.timedelta64(560,"m"); pre=np.where(np.isnat(et),L["opn"]&np.isfinite(L["eo"]),et<lim)
t=pd.read_parquet(D/"rd_min.parquet"); t["pre"]=pre[t.a.values]; t["opn"]=L["opn"][t.a.values]; t.to_parquet(D/"rd_min.parquet"); print("rows",len(t),"accepted before 09:20",t.pre.mean().round(3),"crosstab with the table's flag",pd.crosstab(t.pre,t.opn).values.tolist(),"no time",np.isnat(et[t.a.values]).sum())
x=t[(t.z>.95)&(t.hs<.005)&(t.mc>=5e8)]; r=(x.c/x.op-1).clip(-.5,.5); print("over .95, opening to close: bought in time",100*r[x.pre].mean().round(4),x.pre.sum(),"accepted later that day (look-ahead)",100*r[~x.pre].mean().round(4),(~x.pre).sum())
