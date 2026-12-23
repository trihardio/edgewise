import pandas as pd
d=pd.read_parquet('scripts/research/round20/macro_new/data/lse/calendar.parquet'); d['y']=d.date.astype(str).str[2:4]
x=d[d.consensus.notna()&d.actual.notna()].copy()
print(pd.crosstab(x.region_code,x.y).to_string())
x['ev']=x.event.str.replace(r'\s(JAN|FEB|MAR|APR|MAY|JUN|JUL|AUG|SEP|OCT|NOV|DEC|Q\d)\b.*','',regex=True)
u=x[x.region_code=='US']; print({k:v for k,v in u.ev.value_counts().items() if any(w in k for w in ('EIA','API','WASDE','Baker','NOPA','Crop'))})
g=x[x.event.str.contains('EIA Natural')]; print(g.groupby('y').size().to_dict()); print(g[['datetime','actual','previous','consensus','forecast']].iloc[[0,1,200,-2,-1]].to_string())
