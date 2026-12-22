"""What it really costs to trade today: best bid and ask of every open Polymarket market with $20,000+ traded."""
import pandas as pd,urllib.parse
from dl_pm import g
rows=[];cur=None
for _ in range(80):
    q={"closed":"false","volume_num_min":20000,"limit":100}
    x=g("https://gamma-api.polymarket.com/markets/keyset?"+urllib.parse.urlencode({**q,**({"after_cursor":cur} if cur else {})}))
    for m in x['markets']:
        if m.get('bestBid') is None or m.get('bestAsk') is None or not m.get('endDate'): continue
        rows.append((m['id'],m['question'],float(m['bestBid']),float(m['bestAsk']),m['volumeNum'],m.get('liquidityNum') or 0,m['endDate'],m.get('feeType') or '-',bool(m.get('negRisk')),m.get('gameStartTime') is not None,(m.get('events') or [{}])[0].get('id')))
    cur=x.get('next_cursor')
    if not cur: break
d=pd.DataFrame(rows,columns='id q bid ask vol liq end fee neg sport ev'.split());d.to_parquet('data/pm_open.parquet');d['mid']=(d.bid+d.ask)/2;d['sp']=(d.ask-d.bid)*100
d['H']=(pd.to_datetime(d.end,utc=True,errors='coerce',format='mixed')-pd.Timestamp.now('UTC')).dt.total_seconds()/86400
print(len(d));z=d[(d.H>0)&(d.H<150)]
print(z.groupby([z.sport,pd.cut(z.mid,[0,.02,.05,.1,.2,.4,.6,.8,.9,.95,.98,1])],observed=True).agg(n=('sp','size'),sp=('sp','median'),sp75=('sp',lambda x:x.quantile(.75)),liq=('liq','median')).round(1).to_string())
print(d.fee.value_counts().head(12).to_dict())
