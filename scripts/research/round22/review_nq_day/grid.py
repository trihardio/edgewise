"""5-minute session grids + night prices + contract-change jump per market -> data/<m>.npz (reviewer's own)."""
from prep import *
(HERE/"data").mkdir(exist_ok=True)
w=pd.read_parquet(ROOT/"data/cache/brief/week_daily.parquet")[["ES","NQ"]]; w.index=pd.to_datetime(w.index).tz_localize(None).normalize()

def build(m):
    d=load(m); mins=(d.ny.dt.hour*60+d.ny.dt.minute).to_numpy(); day=d.ny.dt.tz_localize(None).dt.normalize().to_numpy()
    rth=(mins>=570)&(mins<960); r=d[rth]; rd=day[rth]; rm=mins[rth]
    days,ix=np.unique(rd,return_inverse=True); n=np.bincount(ix); D=len(days)
    k=(rm-570)//5; key=ix*78+k
    g=r.groupby(key); a=g.agg(o=("open","first"),h=("high","max"),l=("low","min"),c=("close","last"),v=("volume","sum"))
    pv=((r.high+r.low+r.close)/3*r.volume).groupby(key).sum()
    A={x:np.full(D*78,np.nan) for x in "ohlcvp"}
    for x in "ohlcv": A[x][a.index]=a[x]
    A["p"][pv.index]=pv
    o1=np.full(D*78,np.nan); q1=(rm-570)%5==1; o1[key[q1]]=r.open.to_numpy()[q1]          # open one minute into each 5-minute bar
    A={x:y.reshape(D,78) for x,y in A.items()}; A["o1"]=o1.reshape(D,78)
    # halts: carry last close forward, zero volume (no trade possible inside, flagged by NaN volume before fill)
    miss=np.isnan(A["c"])
    for j in range(1,78):
        q=miss[:,j]
        for x in "ohlc": A[x][q,j]=A["c"][q,j-1]
        A["v"][q,j]=0; A["p"][q,j]=0
    A["o1"]=np.where(np.isnan(A["o1"]),A["c"],A["o1"])
    full=n>=370
    last=g.close.last().groupby(level=0).last()
    lastc=r.close.groupby(ix).last().to_numpy()
    # first 1-minute open at or after 16:00, and one minute later, same date
    aft=(mins>=960)&(mins<1020); s=pd.Series(d.open.to_numpy()[aft]).groupby(day[aft]); o16=s.first().reindex(days).to_numpy()
    m1=pd.Series(d.open.to_numpy()[mins==961],index=day[mins==961]).reindex(days).to_numpy()
    c1=r.close.to_numpy(); q=pd.DataFrame({"i":ix,"m":rm,"c":c1})
    piv=q[q.m.isin([839,899,929,944,959])].pivot(index="i",columns="m",values="c").reindex(range(D))
    # contract change: basis jump against the cash index in expiry week, Monday..Wednesday
    b=np.log(pd.Series(lastc,index=pd.to_datetime(days))[full]/w[m].reindex(pd.to_datetime(days))[full]).dropna()
    db=b.diff(); jump=pd.Series(0.0,index=pd.to_datetime(days))
    for y in range(2017,2027):
        for qn in (3,6,9,12):
            f=pd.Timestamp(year=y,month=qn,day=1); f+=pd.Timedelta(days=(4-f.day_of_week)%7+14)
            s=db[(db.index>=f-pd.Timedelta(days=4))&(db.index<=f-pd.Timedelta(days=2))]
            if y==2020 and qn==3: jump[pd.Timestamp("2020-03-16")]=0.0; continue
            if len(s): i=s.abs().idxmax(); jump[i]=s[i]
    np.savez(HERE/f"data/{m}.npz",days=days,full=full,lastc=lastc,o16=o16,o1601=m1,jump=jump.to_numpy(),c14=piv[839],c15=piv[899],c1530=piv[929],c1545=piv[944],c16=piv[959],**A)
    print(m,D,full.sum(),"jumps/yr %",(jump.groupby(jump.index.year).sum()*100).round(2).to_dict())
for m in sys.argv[1:] or ["NQ","ES"]: build(m)
