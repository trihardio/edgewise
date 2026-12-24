import pandas as pd
L='./scripts/research/round21/physical_weekly/data/'
for f in ['insp','sales','px','px2']:
    d=pd.read_parquet(L+f'{f}.parquet'); print('##',f,d.shape,d.index[:2]); print(d.dtypes.to_string()[:700] if d.shape[1]<40 else str(list(d.columns))[:900]); print(d.head(2).to_string()[:500])
