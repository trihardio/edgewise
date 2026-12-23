"""262 small FinMind files -> one parquet (git ignores that type)"""
import json,glob,os,pandas as pd
o=[pd.DataFrame(json.load(open(f)).get('data') or []).assign(code=os.path.basename(f)[:4]) for f in sorted(glob.glob('data/fm/*.json'))]
x=pd.concat([d for d in o if len(d.columns)>1],ignore_index=True)[['code','revenue_year','revenue_month','revenue']]; x.to_parquet('data/fm_sales.parquet'); print(x.shape,x.code.nunique())
