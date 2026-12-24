"""Range reads of the public minute-bar set mito0o852/OHLCV-1m (all US tickers, monthly files 1992-01 to 2026-03): footers and the row groups of the tickers asked for, at the shared speed cap."""
import sys, time, io, urllib.request
from pathlib import Path
import numpy as np, pandas as pd, pyarrow.parquet as pq
H=Path(__file__).resolve().parent; D=H/"data"; sys.path.insert(0,str(H.parents[1]/"round20")); import net
U="https://huggingface.co/datasets/mito0o852/OHLCV-1m/resolve/main/data/ohlcv_%s.parquet"
def rng(u,a,z,tries=12):
    for i in range(tries):
        try:
            t0=time.monotonic(); b=bytearray()
            with urllib.request.urlopen(urllib.request.Request(u,headers={**net.AGENT,"Range":f"bytes={a}-{z}"}),timeout=40) as r:
                size=int(r.headers["Content-Range"].split("/")[1])
                while c:=r.read(65536): b+=c; time.sleep(max(0.,len(b)/net.RATE-(time.monotonic()-t0)))
            if len(b)==min(z,size-1)-a+1: return bytes(b),size
        except OSError as e: print("drop",str(e)[:70],flush=True); time.sleep(2+2*i)
    raise SystemExit("gave up")
def footer(m):
    p=D/f"foot/{m}.bin"; p.parent.mkdir(exist_ok=True)
    if not p.exists():
        _,s=rng(U%m,0,3); t,_=rng(U%m,max(0,s-1_000_000),s-1); n=int.from_bytes(t[-8:-4],"little")
        if n+8>len(t): t,_=rng(U%m,s-n-8,s-1)
        q=p.with_suffix(".tmp"); q.write_bytes(s.to_bytes(8,"little")+b"PAR1"+t[-(n+8):]); q.rename(p)
    b=p.read_bytes(); return int.from_bytes(b[:8],"little"),pq.read_metadata(io.BytesIO(b[8:]))
class Holes(io.RawIOBase):
    """a file whose known byte ranges are in memory"""
    def __init__(s,size,parts): s.n,s.p,s.o=size,parts,0
    def readable(s): return True
    def seekable(s): return True
    def seek(s,o,w=0): s.o=o if w==0 else s.o+o if w==1 else s.n+o; return s.o
    def tell(s): return s.o
    def read(s,n=-1):
        n=s.n-s.o if n<0 else n
        for a,b in s.p:
            if a<=s.o and s.o+n<=a+len(b): r=b[s.o-a:s.o-a+n]; s.o+=n; return r
        out=bytearray(n)                      # pyarrow joins neighbouring reads: bytes of columns we did not fetch come back as zeros and are not used
        for a,b in s.p:
            lo,hi=max(a,s.o),min(a+len(b),s.o+n)
            if hi>lo: out[lo-s.o:hi-s.o]=b[lo-a:hi-a]
        s.o+=n; return bytes(out)
    def readinto(s,b): r=s.read(len(b)); b[:len(r)]=r; return len(r)
def groups(m,ticks):
    """row groups that can hold one of these tickers (statistics of the ticker column)"""
    s,md=footer(m); c=md.schema.to_arrow_schema().names.index("ticker"); o=[]; t=np.sort(np.array(list(ticks)))
    for g in range(md.num_row_groups):
        st=md.row_group(g).column(c).statistics
        if st is None or not st.has_min_max: o.append(g); continue
        a,b=np.searchsorted(t,st.min),np.searchsorted(t,st.max,"right")
        if b>a: o.append(g)
    return s,md,o
if __name__=="__main__":
    for m in sys.argv[1:]:
        s,md=footer(m); print(m,s/1e6,"MB rows",md.num_rows,"groups",md.num_row_groups,md.schema.to_arrow_schema().names); 
        for g in (0,1,md.num_row_groups//2,md.num_row_groups-1):
            r=md.row_group(g); c=[r.column(k) for k in range(r.num_columns)]; print(" group",g,r.num_rows,[(k.path_in_schema,round(k.total_compressed_size/1e6,2),str(k.statistics.min)[:19] if k.statistics else None,str(k.statistics.max)[:19] if k.statistics else None) for k in c if k.path_in_schema in("timestamp","ticker","close")])
