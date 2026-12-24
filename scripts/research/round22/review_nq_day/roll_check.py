"""18:00 New York gap of every session in expiry weeks (bp), both markets, beside the change I removed (mine) and the lab removed."""
import sys; sys.dont_write_bytecode=True
from prep import *
sys.path.insert(0,str(HERE.parent/"nq_day"))
from roll import factor
from lib import G
T={}
for m in ("NQ","ES"):
    d=load(m); t=d.time; brk=(t.diff()>pd.Timedelta(minutes=50))&(d.ny.dt.hour.isin([18])); g=(d.open/d.close.shift()-1)*1e4
    day=(d.ny.dt.tz_localize(None)+pd.Timedelta(hours=6)).dt.normalize(); T[m]=pd.Series(g[brk].to_numpy(),index=day[brk])
    z=np.load(HERE/f"data/{m}.npz",allow_pickle=True); T[m+"_mine"]=pd.Series(z["jump"]*1e4,index=pd.to_datetime(z["days"]))
    gg=G(m); last=pd.DataFrame(gg.close).ffill(axis=1).iloc[:,-1].to_numpy(); first=pd.DataFrame(gg.open).bfill(axis=1).iloc[:,0].to_numpy()
    T[m+"_lab"]=pd.Series((factor(m,gg.days,np.r_[0,first[1:]/last[:-1]-1])-1)*1e4,index=gg.days)
T=pd.DataFrame(T)
for y in range(2022,2027):
    for q in (3,6,9,12):
        f=pd.Timestamp(year=y,month=q,day=1); f+=pd.Timedelta(days=(4-f.day_of_week)%7+14); s=T.loc[f-pd.Timedelta(days=4):f-pd.Timedelta(days=2)].round(0)
        print(" ; ".join(f"{i:%y%m%d} "+" ".join(f"{v:.0f}" for v in r) for i,r in zip(s.index,s.to_numpy())))
print(list(T.columns))
