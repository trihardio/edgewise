"""Check the minute bars of four dollar pairs by year and store one compact close/open panel."""
from pathlib import Path
import pandas as pd, numpy as np
H=Path(__file__).resolve().parent; R=H.parents[3]; RAW=R/'data/cache/lit_amd/raw'
out={}
for s in ['EURUSD','GBPUSD','AUDUSD','USDJPY']:
    parts=[]
    for y in range(2017,2027):
        d=pd.read_parquet(RAW/f'{s}_1m_{y}.parquet',columns=['time','open','high','low','close'])
        t=pd.to_datetime(d.time); 
        if t.dt.tz is not None: t=t.dt.tz_convert('UTC').dt.tz_localize(None)
        d.index=t; d=d.drop(columns='time').sort_index(); d=d[~d.index.duplicated()]
        r=np.log(d.close).diff(); days=d.index.normalize().nunique()
        print(s,y,str(t.min())[:16],str(t.max())[:16],'rows',len(d),'days',days,'flat%',round(100*(d.high==d.low).mean(),1),'jump>50bp',int((r.abs()>.005).sum()),'gap o-c bp',round(1e4*(np.log(d.open)-np.log(d.close.shift())).abs().mean(),2),flush=True)
        parts.append(d[['open','close']].astype('float32'))
    out[s]=pd.concat(parts)
p=pd.concat({k+'_'+c[0]:v[c] for k,v in out.items() for c in ['open','close']},axis=1).astype('float32')
p.index.name='t'; p.to_parquet(H/'data/fx1m.parquet'); print(p.shape)
