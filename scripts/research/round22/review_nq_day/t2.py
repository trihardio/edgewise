"""Where does the continuous contract change? Basis of the 16:00 futures close against the cash index, and night gaps."""
from prep import *
w=pd.read_parquet(ROOT/"data/cache/brief/week_daily.parquet")[["ES","NQ"]]; w.index=pd.to_datetime(w.index).tz_localize(None).normalize()
out={}
for m in ["NQ","ES"]:
    d=load(m); mins=d.ny.dt.hour*60+d.ny.dt.minute; day=d.ny.dt.tz_localize(None).dt.normalize()
    r=d[(mins>=570)&(mins<960)]; g=r.groupby(day[r.index]); c=g.close.last(); n=g.size()
    b=np.log(c/w[m].reindex(c.index))[n>=370]
    db=b.diff()
    # largest jump per quarter inside [3rd Friday-14d, 3rd Friday+4d]
    rows=[]
    for y in range(2017,2027):
        for q in (3,6,9,12):
            f=pd.Timestamp(y,q,1); f+=pd.Timedelta(days=(4-f.dayofweek)%7+14)
            s=db[(db.index>=f-pd.Timedelta(days=14))&(db.index<=f+pd.Timedelta(days=5))].dropna()
            if len(s): i=s.idxmax(); j=s.idxmin(); rows.append((str(f.date()),str(i.date()),(i-f).days,round(s.max()*1e4),str(j.date()),(j-f).days,round(s.min()*1e4)))
    t=pd.DataFrame(rows,columns=["exp","upday","d+","up_bp","dnday","d-","dn_bp"]); print(m); print(t.to_string(index=False))
    print("basis noise bp std",round(db.std()*1e4,1), "med",round(db.abs().median()*1e4,1))
