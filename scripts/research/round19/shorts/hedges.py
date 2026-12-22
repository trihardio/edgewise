from base import *
def series():
    p=HERE/"data/hedges.parquet"
    if not p.exists():
        L=Lab(); Q=(L.age>180)&(L.qv.rank(axis=1,ascending=False)<=60)
        pd.DataFrame({"btc":L.btc-L.btcf,"alt":L.net.where(Q).mean(axis=1).fillna(0),"btcp":L.btc}).to_parquet(p)
    d=pd.read_parquet(p); d["mix"]=(d.btc+d.alt)/2; return d
