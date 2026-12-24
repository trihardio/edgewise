# Reviewer's own event list, from the raw notice archives and the written rule only.
import pandas as pd,re,os
S='scripts/research/round21/coin_calendar/data/';N='scripts/research/round20/wildcard/data/notice/';O='scripts/research/round21/review_coin_calendar/'
L=[]
for c in ['48','49','93','128','157','161']:
    for l in open(N+c+'.tsv',encoding='utf8'):
        p=l.rstrip('\n').split('\t')
        if len(p)>=4:L.append((int(p[1]),'binance',p[3],int(p[1])))
tg=pd.read_parquet(S+'binance_announcements.parquet')
for t,x in zip(tg.ts,tg.text):
    if x: L.append((int(t.timestamp()*1000),'binance_tg',x.split(' | ')[0][:300],0))
for l in open(S+'kc/all.tsv',encoding='utf8'):
    p=l.rstrip('\n').split('\t'); L.append((int(p[0]),'kucoin',p[1],0))
for l in open(S+'okx/all.tsv',encoding='utf8'):
    p=l.rstrip('\n').split('\t'); L.append((int(p[2]),'okx',p[3],int(p[1])))
d=pd.DataFrame(L,columns=['ms','src','title','ptime']); d['t']=pd.to_datetime(d.ms,unit='ms',utc=True)
x=d.title.str.lower()
done=x.str.contains(r'\b(?:completed|completes|complete|concluded|has been|have been|finished|now open|resumed|reopened|re-opened|resumes|reopens)\b')
A=x.str.contains(r'swap|migrat|merge|rebrand|redenominat|ticker|rename|name change|conversion|splitting|consolidation')
B=x.str.contains(r'integrat')&x.str.contains('deposit')&x.str.contains(r'complet')
bad=x.str.contains(r'campaign|reward|competition|giveaway|airdrop|stock|wallet maintenance|prize|learn|earn|quiz')
e=d[((done&A)|B)&~bad].drop_duplicates(['src','title','ms']).sort_values('t'); e['kind']=['B' if b else 'A' for b in B[e.index]]
e.to_csv(O+'cand.csv',index=False)
print(len(e),e.groupby(['src','kind']).size().to_dict(),e.t.dt.year.value_counts().sort_index().to_dict())
