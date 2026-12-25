"""Prices at a local clock minute, one row a business day, from the minute panel."""
from pathlib import Path
import pandas as pd, numpy as np
H=Path(__file__).resolve().parent
PAIRS=['EURUSD','GBPUSD','AUDUSD','USDJPY']; SIGN=dict(EURUSD=-1,GBPUSD=-1,AUDUSD=-1,USDJPY=1)  # sign that makes a rise = dollar rises
def panel():
    p=pd.read_parquet(H/'data/fx1m.parquet'); return p
class Clock:
    """open price of the first bar at or after the asked minute (at most 5 minutes late): a price available then."""
    def __init__(s,p):
        full=pd.date_range(p.index.min().floor('D'),p.index.max().ceil('D'),freq='1min')
        s.t0=full[0]; o=p[[c for c in p if c.endswith('_o')]].reindex(full).bfill(limit=5)
        s.o=np.log(o.to_numpy('float64')); s.cols=[c[:6] for c in o.columns]
    def at(s,tz,days,hhmm,shift=0):
        h,m=map(int,hhmm.split(':')); t=pd.DatetimeIndex(days)+pd.Timedelta(days=shift,hours=h,minutes=m)
        u=t.tz_localize(tz,ambiguous='NaT',nonexistent='shift_forward').tz_convert('UTC').tz_localize(None)
        i=((u-s.t0)/pd.Timedelta(minutes=1)); ok=(~pd.isna(i))&(i>=0)&(i<len(s.o)); ii=np.where(ok,np.nan_to_num(i),0).astype(int)
        return pd.DataFrame(np.where(np.asarray(ok)[:,None],s.o[ii],np.nan),index=days,columns=s.cols)
def st(x):
    x=pd.Series(x).dropna(); n=len(x); return x.mean()*1e4, x.mean()/x.std()*np.sqrt(n) if n>5 else np.nan, n
def hist(s):
    """HistData copy with a wrong 'UTC' stamp: New York time plus 5 hours to 2018, the London wall clock from 2019 (clk2.py compares it with the first source). Repaired here."""
    h=pd.read_parquet(H/f'data/h_{s.lower()}.parquet'); cut=pd.Timestamp('2019-01-01'); a=h.index[h.index<cut]; b=h.index[h.index>=cut]; k=dict(ambiguous='NaT',nonexistent='NaT')
    i=(a-pd.Timedelta(hours=5)).tz_localize('America/New_York',**k).tz_convert('UTC').append(b.tz_localize('Europe/London',**k).tz_convert('UTC')).tz_localize(None)
    h.index=i; h=h[~i.isna()]; h=h[~h.index.duplicated()].sort_index(); h.columns=[f'{s.upper()}_o',f'{s.upper()}_c']; return h
