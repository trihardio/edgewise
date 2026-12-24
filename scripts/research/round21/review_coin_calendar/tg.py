import pandas as pd,re
R='scripts/research/round21/review_coin_calendar/'
e=pd.read_csv(R+'my_events.csv',parse_dates=['t']);b=e[e.src=='binance']; tg=pd.read_parquet(R+'../coin_calendar/data/binance_announcements.parquet').dropna()
k=lambda s:re.sub(r'\W+','',s.lower())[:60]; T={}
for t,x,ed in zip(tg.ts,tg.text,tg.edited): T.setdefault(k(x),(t,ed))
g=[((T[k(x)][0]-t).total_seconds()/60,T[k(x)][1]) if k(x) in T else None for t,x in zip(b.t,b.title)]
s=pd.Series([x[0] for x in g if x]); print(len(b),'exact title on Telegram',len(s),'median min',s.median().round(1),'p90',s.quantile(.9).round(1),'max',s.max().round(0),'edited',sum(x[1] for x in g if x)); print([x for x,y in zip(b.title,g) if y is None][:6])
x=pd.read_csv(R+'../coin_calendar/returns_reopen_fade.csv',index_col=0)
