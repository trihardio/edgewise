import sys; sys.path.insert(0,'scripts/research/round21/review_coin_calendar')
from sim import *
e=pd.read_csv(R+'my_events.csv',parse_dates=['t']); e=e[~((e.sym=='GALUSDT')&(e.t.dt.year==2022))&~((e.sym=='NEOUSDT')&(e.t.dt.year==2022))]
b=pd.read_csv(R+'../coin_calendar/reopen_events.csv',parse_dates=['utc']); from ev2map import S
L=[]
for r in b.itertuples():
    h=int((r.utc-ix[0])/pd.Timedelta('1h')); c=[i for i in S.get(r.cs,[]) if 0<=h<n and Q[i,h]>0]
    if c: L.append(dict(t=r.utc,h=h,i=c[0],age=r.age,title=r.title,kind='B' if r.kind=='net' else 'A',src=r.src))
L=pd.DataFrame(L)
def go(nm,ev,**k):
    M=grid(ev,**k); r,ch=roll(M); a=M.loc['2022':].mean(axis=1); s=stats(r); x=stats(r[r.index.year!=2025]); al=stats(a)
    f=lambda d:'/'.join(str(float(v)) for v in d.values()); print(f"{nm:16s} n{len(ev):4d} roll {f(s)} | {f(yrs(r))} | ex25 {f(x)} | all72 {f(al)}",flush=True); return r,ch
W=sys.argv[1] if len(sys.argv)>1 else "0"
if W=='1':
    r,ch=go('mine',prep(e)); r.rename('ret').rename_axis('date').to_csv(R+'returns_mine.csv')
    r,ch=go('lab events',prep(L)); r.rename('ret').rename_axis('date').to_csv(R+'returns_labevents.csv')
    r,ch=go('mine age60+',prep(e[e.age>=60])); r.rename('ret').rename_axis('date').to_csv(R+'returns_perps60.csv'); print({y:c for y,c in ch.items() if y>2024})
    go('lab age60+',prep(L[L.age>=60]))
if W=='2':
    o=e[e.age>=60]
    go('mine young +1%',prep(e),young=.01); go('old costs x2',prep(o),cm=2.); go('old 6h late',prep(o,7)); go('old 24h late',prep(o,25)); go('old stop25',prep(o),stop=.25)
if W=='3':
    o=e[e.age>=60]
    go('old no kucoin',prep(o[o.src!='kucoin'])); go('old A swaps',prep(o[o.kind=='A'])); go('old B network',prep(o[o.kind=='B'])); go('old 2x',prep(o),lev=2.)
