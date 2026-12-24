import json,glob,collections,os
import pandas as pd
D="scripts/research/round21/wildcard/data/"
rows=[]
for s in ["KXAAAGASD","KXDIESELD"]:
    for f in sorted(glob.glob(D+f"mk/{s}_*.json")):
        j=json.load(open(f)); rows+=[dict(m,s=s) for m in (j.get('m') or [])]
m=pd.DataFrame(rows).drop_duplicates('t'); m['v']=m.v.astype(float); m=m[m.c>='2026-03']
m.to_pickle(os.path.dirname(__file__)+'/data/markets.pkl')
have={}
for s in ["KXAAAGASD","KXDIESELD"]:
    have.update(dict.fromkeys(l.split('\t')[0] for l in open(D+f"pk/{s}.tsv")))
m['have']=m.t.isin(have)
print(m.groupby(['s','have']).v.describe().to_string())
print(m[~m.have].sort_values('v').tail(5)[['t','v','x','r']])
m['mo']=m.c.str[:7]; print(m.groupby(['s','mo','have']).size().unstack())
print(m.r.value_counts(), m.st.value_counts(), m.x.isna().sum())
