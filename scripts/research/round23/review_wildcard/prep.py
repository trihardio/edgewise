"""Own price and spread tables from the raw minute files. Price at T = open of the first bar labelled T..T+4 min."""
import pandas as pd, numpy as np, glob, gc
W='scripts/research/round23/wildcard/data/'; R='scripts/research/round23/review_wildcard/data/'
TK=['08:00','08:30','09:00','09:15','09:30','09:52','09:53','09:54','09:55','09:56','09:57','09:58','10:05','10:10','10:15','10:20','10:30','10:45','11:00','11:30','12:00','15:00']
LN=['10:00','12:00','13:15','14:00','15:00','15:58','15:59','16:00','16:01','16:30','17:00','18:00']
days=pd.bdate_range('2001-01-01','2026-12-24')
def wall_to_utc(ix,tz): return ix.tz_localize(tz,ambiguous='NaT',nonexistent='NaT').tz_convert('UTC').tz_localize(None)
def load(p):
    h=pd.read_parquet(W+f'h_{p.lower()}.parquet',columns=['open'])['open']; h=h[h.index<'2017-01-01']
    h.index=wall_to_utc(h.index-pd.Timedelta(hours=5),'America/New_York'); h=h[h.index.notna()]
    L=[]
    for y in range(2017,2027):
        a=pd.read_parquet(f'data/cache/lit_amd/raw/{p}_1m_{y}.parquet',columns=['time','open']); s=a.set_index('time')['open'].astype('float32'); s.index=s.index.tz_localize(None); L.append(s)
    for x in L: x.index=x.index.as_unit('ns')
    h.index=h.index.as_unit('ns'); s=pd.concat([h]+L).sort_index(); s=s[(s>0)]; return s[~s.index.duplicated()]
def at(s,tz,hms,tol=4):
    ix=s.index.values; v=s.values; out={}
    for hm in hms:
        T=wall_to_utc(days+pd.Timedelta(hm+':00'),tz); t=T.as_unit('ns').values; k=np.searchsorted(ix,t); k2=np.minimum(k,len(ix)-1)
        ok=(ix[k2]>=t)&(ix[k2]<=t+np.timedelta64(tol,'m')); out[hm]=np.where(ok,v[k2],np.nan)
    return pd.DataFrame(out,index=days)
if __name__=='__main__':
    s=load('USDJPY'); print(len(s),s.index[0],s.index[-1])
    at(s,'Asia/Tokyo',TK).to_parquet(R+'tk_USDJPY.parquet'); at(s,'Europe/London',LN).to_parquet(R+'ln_USDJPY.parquet'); del s; gc.collect()
    for p in ('EURUSD','GBPUSD','AUDUSD'):
        s=load(p); at(s,'Europe/London',LN).to_parquet(R+f'ln_{p}.parquet'); print(p,len(s)); del s; gc.collect()
    # Dukascopy: label is New York wall clock (checked in bid.py); mid/bid level and spread
    for p,dirn,tz,hms in [('USDJPY','lop','Asia/Tokyo',TK),('USDJPY','lop','Europe/London',LN)]+[(q,'lop_'+q.lower(),'Europe/London',LN) for q in ('EURUSD','GBPUSD','AUDUSD')]:
        L=[]
        for f in sorted(glob.glob(W+dirn+'/*.parquet')):
            d=pd.read_parquet(f,columns=['open','spread_avg']); d.index=wall_to_utc(d.index.tz_localize(None),'America/New_York').as_unit('ns'); L.append(d[d.index.notna()])
        d=pd.concat(L).sort_index(); d=d[~d.index.duplicated()]
        k='tk' if tz=='Asia/Tokyo' else 'ln'
        at(d.open,tz,hms).to_parquet(R+f'd{k}_{p}.parquet'); at(d.spread_avg,tz,hms).to_parquet(R+f's{k}_{p}.parquet'); print(p,k,len(L),'months',len(d)); del d,L; gc.collect()
