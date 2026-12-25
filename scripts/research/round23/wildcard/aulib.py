from fxlib import *
def metal(m='XAU'):
    """Open prices, UTC: HistData copy to 20 March 2025, LSE 5-minute bars after it."""
    h=hist(m+'USD'); c=m+'USD_o'; s=h[c].dropna(); p=H/f'data/lse_{m}.parquet'
    if p.exists():
        d=pd.read_parquet(p); i=pd.DatetimeIndex(d['time']); i=i.tz_convert('UTC').tz_localize(None) if i.tz is not None else i; l=pd.Series(d['open'].astype('float64').values,i).sort_index(); l=l[~l.index.duplicated()]; s=pd.concat([s[:'2025-03-20 23:59'],l['2025-03-21':]])
    return s[(np.log(s/s.rolling(31,center=True,min_periods=1).median())).abs()<.02].rename(c).to_frame()
def sse(): 
    d=pd.read_parquet(H/'data/sse.parquet').index; return (d.tz_localize(None) if d.tz else d).normalize()
