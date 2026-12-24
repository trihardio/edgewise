"""4-hour step returns and funding for all Binance perps from raw hourly bars (own build).
Step t covers open[t] to open[t+4h]. Funding stamped s is paid by whoever holds in the step that ends at s (s rounded to the hour)."""
import numpy as np, pandas as pd, glob, os
R='./scripts/research/round16/p2_data/'
S=pd.date_range('2020-01-01','2026-12-01',freq='4h'); n=len(S)-1
def one(f,ff):
    d=pd.read_parquet(f,columns=['open','close','volume']); d.index=pd.DatetimeIndex(d.index).tz_localize(None) if d.index.tz else d.index
    v=np.flatnonzero(d.volume.values>0)
    if not len(v): return None
    d=d.iloc[v[0]:v[-1]+1]
    last=d.index[-1]+pd.Timedelta(hours=1)
    # price at each hour = open; after the last bar = last close
    o=d.open.copy(); o.loc[last]=d.close.iloc[-1]
    p=o.reindex(S,method='ffill'); p[S>last]=np.nan
    first=d.index[0]
    # first step: from first print
    k=S.searchsorted(first,side='right')-1
    if 0<=k<len(S) and np.isnan(p.iloc[k]): p.iloc[k]=d.open.iloc[0]
    e=S.searchsorted(last,side='left')
    if e<len(S) and np.isnan(p.iloc[e]): p.iloc[e]=d.close.iloc[-1]
    r=(p.shift(-1)/p-1).values[:-1].astype('f4')
    fu=np.zeros(n,'f4')
    if os.path.exists(ff):
        g=pd.read_parquet(ff); c=[x for x in g.columns if 'rate' in x.lower()][0]
        ix=g.index if isinstance(g.index,pd.DatetimeIndex) else pd.to_datetime(g.iloc[:,0],utc=True)
        ix=pd.DatetimeIndex(ix); ix=ix.tz_convert('UTC').tz_localize(None) if ix.tz else ix
        ix=ix.round('1h')
        j=S.searchsorted(ix,side='left')-1
        ok=(j>=0)&(j<n); np.add.at(fu,j[ok],g[c].values[ok].astype('f4'))
    return r,fu
if __name__=='__main__':
    for ex in ('binance','bybit'):
        fs=sorted(glob.glob(R+ex+'/1h/*.parquet')); syms=[];Rr=[];F=[]
        for f in fs:
            s=os.path.basename(f)[:-8]; a=one(f,R+f'{ex}/funding/{s}.parquet')
            if a is None: continue
            syms.append(s);Rr.append(a[0]);F.append(a[1])
        np.savez('data/px_%s.npz'%ex,ret=np.array(Rr).T,fund=np.array(F).T,syms=np.array(syms))
        print(ex,len(syms),np.nanmax(np.abs(np.array(Rr))),np.isfinite(np.array(Rr)).sum())
