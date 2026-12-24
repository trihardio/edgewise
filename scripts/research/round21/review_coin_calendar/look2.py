import pandas as pd
d='scripts/research/round16/p2_data/binance/'
for s in ['BTCUSDT','AAVEUSDT','FTMUSDT','SUSDT']:
    a=pd.read_parquet(d+f'1h/{s}.parquet'); f=pd.read_parquet(d+f'funding/{s}.parquet')
    print(s,a.shape,a.dtypes.to_dict() if s=='BTCUSDT' else '',a.index[:1],a.index[-1:]); print(a.tail(1).to_string()); print(f.shape,f.tail(2).to_string())
