from lib import *
P=Panel(); T=base(P); T.astype(np.float32).to_parquet(HERE/'data/base_T.parquet')
x=line('base r17 costs',pnl(P,T,drift=False),'a0'); line('base drift costs',pnl(P,T),'a0'); line('base 2x',pnl(P,T,2),'a0'); line('base gross',pnl(P,T,0),'a0')
_,tu=pnl(P,T,parts=True); print('turnover/day',tu['2021':].mean())
for l in (2,3,5,8): line(f'lag {l}',pnl(P,T,lag=l),'a0')
line('long leg',pnl(P,T.clip(lower=0)*2)); line('short leg',pnl(P,T.clip(upper=0)*2))
alt=P.ret.where(P.uni(80).shift(1,fill_value=False)).mean(axis=1); line('alts ew',alt); line('btc',P.net['binance:BTCUSDT'])
b=pnl(P,T); m=pd.DataFrame({'b':b,'a':alt})['2020-09':].resample('ME').sum(); print(m.b.groupby(m.a>0).agg(['mean','count']))
