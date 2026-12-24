"""curl config for the petrol markets that traded but whose hourly quotes the lab never downloaded"""
import pandas as pd, os
H=os.path.dirname(os.path.abspath(__file__)); m=pd.read_pickle(H+"/data/m.pkl"); q=pd.read_pickle(H+"/data/q.pkl"); m['v']=m.v.astype(float)
z=m[(m.s=='KXAAAGASD')&~m.t.isin(set(q.t))].copy(); big=z[z.v>5000]
print(z.groupby([z.c.str[:7],pd.cut(z.v,[-1,0,300,1000,5000,1e9])],observed=True).size().unstack())
print("volume share missing by month",(z.groupby(z.c.str[:7]).v.sum()/m[m.s=='KXAAAGASD'].groupby(m.c.str[:7]).v.sum()).round(2).to_dict()); print(z.c.str[11:16].value_counts().to_dict())
z=z[z.v>0].sort_values('day',ascending=False); B="https://api.elections.kalshi.com/trade-api/v2/"; out=[]
for r in z.itertuples():
    c=int(pd.Timestamp(r.c[:19]).timestamp()); o=max(int(pd.Timestamp(r.o[:19]).timestamp()),c-162000); p="historical/markets/"+r.t if r.c<"2026-11-04T12" else f"series/KXAAAGASD/markets/{r.t}"
    f=f"{H}/data/cd/{r.t}.json"
    if not os.path.exists(f): out.append(f'url = "{B}{p}/candlesticks?start_ts={o}&end_ts={c+3600}&period_interval=60"\noutput = "{f}"\nsilent\ncompressed\nfail\nretry = 4\nmax-time = 60\nuser-agent = "paper-research-reader"')
open(H+"/data/cd.cfg","w").write("\nnext\n".join(out)); print(len(out))
