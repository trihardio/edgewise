"""1h bars + funding on the hour for each coin's first 400 days of life (age from `born`), packed flat to data/h1.npz."""
from base import *
sys.path.insert(0,str(R/"round16/p2_data")); import panel
P,u=load(("close",)); f=pd.read_csv(HERE/"out/first_dates.csv",index_col=0)
arr=[];meta=[];n=0
for k,r in u.iterrows():
    born=pd.Timestamp(f.born[k])
    h=panel.load(r.symbol,"1h",r.exchange)
    h=h[h.index<born+pd.Timedelta(days=400)]
    if len(h)<72: continue
    fu=lib.funding(r.exchange,r.symbol); src=1
    if fu is None or not len(fu): fu=lib.fallback_funding(h.index[0],h.index[-1]); src=0
    ix=h.index.as_unit("ns"); g=fu.copy(); g.index=pd.DatetimeIndex(g.index).as_unit("ns").round("h"); g=g.groupby(level=0).sum().reindex(ix).fillna(0)
    a=np.column_stack([ix.asi8/3.6e12,h.open,h.high,h.low,h.close,h.quote_volume,g]).astype(np.float64)
    arr.append(a); meta.append((k,n,n+len(a),str(born),lib.coin_class(r.symbol),src)); n+=len(a)
A=np.concatenate(arr); np.savez(HERE/"data/h1.npz",A=A); pd.DataFrame(meta,columns="key i0 i1 born cls fund".split()).to_csv(HERE/"data/h1_meta.csv",index=False)
print(A.shape,len(meta),pd.DataFrame(meta)[4].value_counts().to_dict())
