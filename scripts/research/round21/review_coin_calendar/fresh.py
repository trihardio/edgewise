import sys,os,glob; sys.path.insert(0,'scripts/research/round21/review_coin_calendar')
from sim import *
D='scripts/research/round21/coin_calendar/data/';o=[]
want={tuple(l.split()) for l in open(D+'fresh.tsv')}
b,et=px(BT),px(ET)
for c,ms in sorted(want):
    p=None
    for v in('bn','kc'):
        f=D+f'fresh/{v}_{c}_{ms}.csv'
        if os.path.exists(f) and os.path.getsize(f):
            q=pd.read_csv(f,header=None).drop_duplicates(0).sort_values(0).set_index(0)
            if len(q)>60 and q[2].sum()>20000: p=q[1];break
    ms=int(ms);h=int((ms/3.6e6)-ix[0].timestamp()/3600)
    if p is None or not 0<=h<n-337: o.append((c,ms,None,None,'none'));continue
    lag=int((p.index[0]-ms)/3.6e6); g=[]
    for k in(168,336):
        t=p[p.index<=p.index[0]+k*3600000]; g.append(np.nan if t.index[-1]<p.index[0]+(k-13)*3.6e6 else t.iloc[-1]/t.iloc[0]-1-.5*(b[h+lag+k]/b[h+lag]-1)-.5*(et[h+lag+k]/et[h+lag]-1) if h+lag+k<n else np.nan)
    o.append((c,ms,*g,lag))
z=pd.DataFrame(o,columns='c ms r168 r336 lag'.split());z['y']=pd.to_datetime(z.ms,unit='ms').dt.year
print('wanted',len(z),'no bars or before 2020',(z.lag=='none').sum(),'after 2020 without bars',((z.lag=='none')&(z.y>=2020)).sum()); a=z[z.lag==0]; print('lag0',len(a),'late start',(z.lag.apply(lambda x:x!='none' and x>0)).sum())
f=lambda s:f'{100*s.mean():+.1f}% med {100*s.median():+.1f} t {s.mean()/s.std()*s.count()**.5:+.1f} n {s.count()}'
for k in('r168','r336'):print(k,f(a[k].astype(float)),'|',{y:round(100*g[k].astype(float).mean(),1) for y,g in a.groupby('y')},'25-26',f(a[a.y>=2025][k].astype(float)))
