"""Minute bars around each event -> data/ah/<month>.parquet: ticker, t (New York), high, close, volume, from 15:00 to 10:30 the next morning. ah_fetch.py [month ...]; without months the sampled ones. The last evening of a month needs no next month: the fill at the open comes from the daily table."""
import fcntl, sys
from mins import *
import pyarrow as pa
v=pd.read_parquet(D/"ah_ev.parquet"); want=sys.argv[1:] or sorted(v[v["take"]].m.unique()); v=v[v.m.isin(want)]; (D/"ah").mkdir(exist_ok=True); COL=["timestamp","high","close","volume"]
def grab(u,a,z):
    with open(net.LOCK,"w") as l: fcntl.flock(l,fcntl.LOCK_EX); return rng(u,a,z)[0]
for m,e in sorted(v.groupby("m"),reverse=True):
    p=D/f"ah/{m}.parquet"
    if p.exists(): continue
    tk={x for c in("ys","tk") for x in e[c].dropna()}; tk|={x.replace("-",".") for x in tk}
    s,md,G=groups(m,tk); n=md.schema.to_arrow_schema().names; o=[]; mb=0; t0=time.time()
    for g in G:
        r=md.row_group(g); part=[]
        def need(c):
            k=r.column(n.index(c)); a=k.data_page_offset if k.dictionary_page_offset is None else min(k.dictionary_page_offset,k.data_page_offset); part.append((a,grab(U%m,a,a+k.total_compressed_size-1))); return k.total_compressed_size
        mb+=need("ticker"); f=pq.ParquetFile(pa.PythonFile(Holes(s,part)),metadata=md); t=f.read_row_group(g,columns=["ticker"]).column(0).to_pandas(); hit=np.flatnonzero(t.isin(tk).values)
        if not len(hit): continue
        for c in COL: mb+=need(c)
        f=pq.ParquetFile(pa.PythonFile(Holes(s,part)),metadata=md); x=f.read_row_group(g,columns=COL).take(hit).to_pandas(); x["ticker"]=t.values[hit]; x["t"]=pd.to_datetime(x.timestamp,utc=True).dt.tz_convert("America/New_York").dt.tz_localize(None); h=x.t.dt.hour*60+x.t.dt.minute; o.append(x[(h>=900)|(h<=630)].drop(columns="timestamp"))
    x=pd.concat(o,ignore_index=True); q=p.with_suffix(".tmp"); x.to_parquet(q); q.rename(p); print(m,"events",len(e),"tickers asked",len(tk),"found",x.ticker.nunique(),"groups",len(G),"MB",round(mb/1e6),"s",round(time.time()-t0),flush=True)
