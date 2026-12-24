import sys; sys.path.insert(0,'scripts/research/round21/review_coin_calendar')
from sim import *
e=pd.read_csv(R+'my_events.csv',parse_dates=['t']); e=e[~((e.sym=='GALUSDT')&(e.t.dt.year==2022))&~((e.sym=='NEOUSDT')&(e.t.dt.year==2022))]
fst=np.array([np.argmax(np.nan_to_num(Q[i])>0) for i in range(len(syms))]); lst=np.array([n-1-np.argmax(np.nan_to_num(Q[i,::-1])>0) for i in range(len(syms))]); bad=set(notalt)
rng=np.random.default_rng(11)
B={h:None for h in(168,336)}
def net(i,h,H):
    z=min(h+H,n-1); c,re=leg(i,h,z,-1); s=.0105 if syms[i] in meme else .0015; x=c[-1]-s*(1+re)
    for j in(BT,ET): a,b=leg(j,h,z,1); x+=.5*(a[-1]-.0007*(1+b))
    return x
for nm,ev in(('all',e),('60+',e[e.age>=60])):
    real={H:np.mean([net(i,h,H) for i,h in zip(ev.i,ev.h)]) for H in(168,336)}
    for how in('same coin','same age, same time'):
        D={168:[],336:[]}
        for _ in range(200):
            ii=[];hh=[]
            for i,h,a in zip(ev.i,ev.h,ev.age):
                if how[5]=='c': k=int(h+rng.choice([-1,1])*rng.integers(480,2880)); j=i
                else:
                    k=h; ag=(h-fst)/24; w=max(10,.25*a) if a<400 else 1e9; c=[x for x in np.where((abs(ag-a)<=w)&(ag>=(0 if a<60 else 60))&(lst>h))[0] if x!=i and x not in bad]
                    if not c: continue
                    j=rng.choice(c)
                if not(0<=k<n-1) or not Q[j,k]>0: continue
                ii.append(j);hh.append(k)
            for H in D: D[H].append(np.mean([net(j,k,H) for j,k in zip(ii,hh)]))
        for H in D: d=100*np.array(D[H]); print(nm,how,H,'real',round(100*real[H],2),'placebo mean',d.mean().round(2),'95th',np.quantile(d,.95).round(2),'max',d.max().round(2),'beaten',(d<100*real[H]).mean(),flush=True)
