import pandas as pd
R='scripts/research/round21/review_coin_calendar/'
t=pd.read_csv(R+'trades168_mine.csv',parse_dates=['t']);b=pd.read_csv(R+'../coin_calendar/reopen_events.csv',parse_dates=['utc'])
t['c']=t.sym.str[:-4].str.replace(r'^(1000|1M)(?=[A-Z])','',regex=True); t=t[~((t.sym=='GALUSDT')&(t.t.dt.year==2022))&~((t.sym=='NEOUSDT')&(t.t.dt.year==2022))]
new=[not((b.cs==r.c)&((b.utc-r.t).abs()<pd.Timedelta('14D'))).any() for r in t.itertuples()]; print(len(t),t.t.dt.date.nunique(),sum(new),t[new].net.mean(),(t.net>0).mean(),t.net.mean()/t.net.std()*len(t)**.5,t.net.mean())
