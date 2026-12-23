import pandas as pd,glob,os
D='scripts/research/round20/asia_stocks/data/tw/'
seen={}
for f in sorted(glob.glob(D+'*.parquet')):
    b=os.path.basename(f); k=''.join(c for c in b if not c.isdigit())
    seen.setdefault(k,[]).append(f)
pd.set_option('display.width',200); pd.set_option('display.max_columns',40)
for k,v in seen.items():
    d=pd.read_parquet(v[len(v)//2]); print('==',k,len(v),os.path.basename(v[0]),os.path.basename(v[-1]),d.shape); print({a:str(b) for a,b in d.dtypes.items()}); print(d.head(2).to_string()[:700])
