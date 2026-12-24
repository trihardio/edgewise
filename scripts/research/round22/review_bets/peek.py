import pandas as pd,sys
from pathlib import Path
B=Path(__file__).resolve().parents[1]/'bets'/'data'
for f in sys.argv[1:]:
    d=pd.read_parquet(B/f'{f}.parquet'); s=str(d.iloc[0].to_dict())
    print('##',f,d.shape,type(d.index).__name__,str(d.index[0])[:40]); print(s if len(s)<900 else list(d.columns))
