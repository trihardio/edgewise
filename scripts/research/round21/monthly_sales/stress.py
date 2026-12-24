"""The claimed chain (its own yearly choices, fixed) under worse conditions: 2x costs, half a percent worse fills, bigger stocks only, one session later, 200-day brake, 1.5x borrowed. stress.py <month|day> <family>"""
from sim import *; from evalb import bench,hedge; import pickle,sys
sp,fam=sys.argv[1]=='day',sys.argv[2]; d=load(); W=pickle.load(open(H/'data/learn2_w.pkl','rb')); mw=np.array([1/6 if k in('sue','rec','acc1','yoy','ep','mom6') else 0 for k in FL]); u=lambda v:v/np.linalg.norm(v)
for Y in W:
    if W[Y]: W[Y]['blend']=u(W[Y]['fm'])+u(mw); W[Y]['blendp']=u(W[Y]['pos'])+u(mw)
days,r0,ch=pickle.load(open(H/f'data/chain_both_{sys.argv[1]}_{fam}.pkl','rb')); vs=sorted({ch[Y] for Y in range(2015,2027)},key=str); kinds=tuple(sorted({v[0] for v in vs})); print('picks',ch)
def ch_(o,**k):
    out=np.full(d.T,np.nan); H_=[]
    for v in vs:
        r,tn,h=book(d,o[v[0]],v[1],v[2],detail=True,**k)
        for Y in range(2015,2027):
            if ch[Y]==v: out[d.y==Y]=r[d.y==Y]; H_+=[x for x in h if d.y[x[0]]==Y]
    return out,H_
def show(t,r): print(t,'%.1f/%.2f/%.0f'%stat(r),years(r,d.y),flush=True)
o=orders(d,None,speed=sp,kinds=kinds,W=W,top=330); r,h=ch_(o); show('as claimed',r); assert np.nanmax(np.abs(r-r0))<1e-6
s=bench().reindex(pd.to_datetime(d.days)).ffill(); ma=(s<s.rolling(200).mean()).shift(1).fillna(False).values
pd.DataFrame(dict(date=d.days,ret=r)).dropna().to_csv(H/f'data/r_{sys.argv[1]}_{fam}.csv',index=False)
b=r[np.isfinite(r)]; best=max(range(2015,2027),key=lambda Y:np.nanprod(1+r[d.y==Y])); show(f'without best year {best}',np.where(d.y==best,np.nan,r)); x,_=ch_(o,mult=2.); show('2x costs',x); x,_=ch_(o,slip=.005); show('fills 0.5% worse',x); x,_=ch_(o,brake=ma); show('cash under the 200-day line of 0050',x)
print('buys a year',round(len(h)/12), 'names',len({i for _,i in h}),'mean value traded on the signal day, m TWD: median',round(np.nanmedian([d.V[max(np.searchsorted(d.entix,t,side='right')-1,0),i] for t,i in h])/1e6,1))
o2=orders(d,None,speed=sp,kinds=kinds,W=W,top=330,amin=5e7); x,_=ch_(o2); show('only stocks trading TWD 50m a day',x); o2=orders(d,None,speed=sp,kinds=kinds,W=W,top=330,amin=2e8); x,_=ch_(o2); show('TWD 200m a day',x)
if sp: o2=orders(d,None,speed=True,lag=1,kinds=kinds,W=W,top=330); x,_=ch_(o2); show('one session later',x)
lev=1.5*r-.5*.05/244; show('1.5x with 5% financing',lev); rng=np.random.default_rng(0)
for t,z in(('1x',b),('1.5x',lev[np.isfinite(lev)])):
    n=0
    for q in range(1000):
        i=(rng.integers(0,len(z)-21,59)[:,None]+np.arange(21)).ravel(); e=np.cumprod(1+z[i]); n+=(e/np.maximum.accumulate(np.r_[1,e])[1:]).min()<.5
    print(t,'chance of a fall by half within five years %.0f%%'%(n/10))
