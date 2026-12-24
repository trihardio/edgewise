import pandas as pd
R='scripts/research/round21/review_coin_calendar/'
a=pd.read_csv(R+'trades168_mine.csv',parse_dates=['t']); b=pd.read_csv(R+'../coin_calendar/reopen_events.csv',parse_dates=['utc'])
import re
a['c']=a.sym.str[:-4].str.replace(r'^(1000|1M)(?=[A-Z])','',regex=True)
used=set();oa=[];pairs=[]
for r in a.itertuples():
    m=b[(b.cs==r.c)&((b.utc-r.t).abs()<pd.Timedelta('14D'))&~b.index.isin(used)]
    if len(m): used.add(m.index[0]);pairs.append((r.c,(m.utc.iloc[0]-r.t).total_seconds()/3600,r.net,m.net168.iloc[0]))
    else: oa.append(r)
p=pd.DataFrame(pairs,columns=['c','dh','me','lab']); print(len(a),len(b),'matched',len(p),'same hour',(p.dh==0).sum(),'mean me/lab',p.me.mean().round(4),p.lab.mean().round(4),'max gap',(p.me-p.lab).abs().max()); print(p[p.dh!=0].round(3).to_string(index=False)[:900]); q=p[(p.dh==0)&((p.me-p.lab).abs()>.01)];print(q.round(3).to_string(index=False)[:600])
print('ONLY MINE');[print(f'{r.t:%y-%m-%d %H}',r.c,round(r.age),round(r.net,3),r.src[:3],r.title[:62]) for r in oa]
