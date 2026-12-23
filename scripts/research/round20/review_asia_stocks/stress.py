"""attacks on my rebuild: costs, worse fills, bigger stocks, random picks, market exposure, one year or a few trades, facts chosen without hindsight"""
from core import *; from gap import scores2; import json, warnings; warnings.simplefilter('ignore')
b,y0,c0=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); A=panel(b); G=facts(A); U,S=scores(A,G); Rr=returns(A); ent=pd.DatetimeIndex(A['ent']); yr=ent.year.values; on=yr>=c0
def P(tag,x,extra=''): s=stat(x[on]); print(f"{tag:44s} {s['cagr']:.1f} {s['sh']:.2f} {s['dd']:.1f} {extra}",flush=True)
def run(S,**k): return {v:book(A,S[v[0]],Rr,v[1],v[2],**k)[0] for v in VERS}
base=run(S); c,ch=chain(base,A,y0,c0); P('chain',c,years(c,A))
for tag,k in(('2x costs',dict(mult=2.)),('0.5% worse every fill',dict(slip=.005)),('1% worse every fill',dict(slip=.01))): P(tag,chain(run(S,**k),A,y0,c0)[0])
for a in(5e7,2e8): S2={k:np.where(A['V']>=a,v,np.nan) for k,v in S.items()}; P(f'traded value from {a:.0e}',chain(run(S2),A,y0,c0)[0])
ys={y:np.nanprod(1+c[yr==y]) for y in range(c0,2027)}; best=max(ys,key=ys.get); P(f'without {best}',np.where(yr==best,np.nan,c)); z=c.copy(); z[np.argsort(-np.nan_to_num(z))[:6]]=np.nan; P('without the 6 best months',z)
for lo,hi in((c0,2014),(2015,2020),(2021,2026)):
    if lo<=hi: s=stat(np.where((yr>=lo)&(yr<=hi),c,np.nan)); print(f"   {lo}-{hi}: {s['cagr']:.1f} {s['sh']:.2f} {s['dd']:.1f}")
# benchmarks: open-to-open is close enough to close-of-previous-day; use adjusted closes the day before entry
def yb(f):
    j=json.load(open(f'data/{f}'))['chart']['result'][0]; q=j['indicators']; a=pd.Series(q['adjclose'][0]['adjclose'],pd.to_datetime(np.array(j['timestamp'])+28800,unit='s').normalize()).dropna(); a=a[~a.index.duplicated()]
    if '0050' in f: a=a.copy()
    i=np.searchsorted(a.index,ent)-1; v=np.where(i>=0,a.values[np.maximum(i,0)],np.nan); r=np.full(len(v),np.nan); r[:-1]=v[1:]/v[:-1]-1; return r
tw,e50=yb('y_%5ETWII.json'),yb('y_0050.TW.json'); EW=np.array([np.nanmean(np.where(U[t]&Rr[2][t],Rr[0][t],np.nan)) if U[t].any() else np.nan for t in range(A['T'])]); EW[-1]=np.nan
for n,m in(('TAIEX price only',tw),('0050 with dividends',e50),('equal list, no costs',EW)):
    q=on&np.isfinite(c)&np.isfinite(m); s=stat(np.where(q,m,np.nan)); w=c[q].std()/m[q].std(); lv=stat(np.where(q,m*w,np.nan)); X=np.c_[np.ones(q.sum()),m[q]]; B=np.linalg.lstsq(X,c[q],rcond=None)[0]; e=c[q]-X@B; se=np.sqrt(e.var(ddof=2)*np.linalg.inv(X.T@X)[0,0])
    print(f"{n:24s} from {ent[q][0]:%Y-%m} {s['cagr']:.1f} {s['sh']:.2f} {s['dd']:.1f} | at our swings {lv['cagr']:.1f} | beta {B[1]:.2f} alpha {B[0]*1200:.1f}%/yr t {B[0]/se:.1f}")
    for lo in(2015,2021):
        q2=q&(yr>=lo); X=np.c_[np.ones(q2.sum()),m[q2]]; B=np.linalg.lstsq(X,c[q2],rcond=None)[0]; e=c[q2]-X@B; se=np.sqrt(e.var(ddof=2)*np.linalg.inv(X.T@X)[0,0]); print(f"     from {lo}: ours {stat(c[q2])['cagr']:.1f}, it {stat(m[q2])['cagr']:.1f}, at our swings {stat(m[q2]*c[q2].std()/m[q2].std())['cagr']:.1f}, alpha {B[0]*1200:.1f} t {B[0]/se:.1f}")
# random picks, same keep rule and a score that persists as much as ours
rng=np.random.default_rng(3); pc=rank(S['mix'],np.isfinite(S['mix'])); a,d=pc[:-1].ravel(),pc[1:].ravel(); k=np.isfinite(a)&np.isfinite(d); rho=np.corrcoef(a[k],d[k])[0,1]; o=[]
for _ in range(100):
    z=rng.standard_normal(S['mix'].shape)
    for t in range(1,len(z)): z[t]=rho*z[t-1]+(1-rho**2)**.5*z[t]
    o.append(stat(book(A,np.where(np.isfinite(S['mix']),z,np.nan),Rr,20,4)[0][on])['cagr'])
print('random 20/4 books, rho %.2f: 5/50/95/max'%rho,np.percentile(o,[5,50,95,100]).round(1),'mix_20_4',round(stat(base[('mix',20,4)][on])['cagr'],1))
# what carries it
r={k:rank(v,U) for k,v in G.items() if v is not None}
for n,ks in(('mom6 only',['mom6']),('ep only',['ep']),('mom6+ep, no sales',['mom6','ep']),('four sales ranks',SALES),('sales+mom6',SALES+('mom6',)),('sales+ep',SALES+('ep',))):
    ks=[k for k in ks if k in r]
    if ks: P('20/4 '+n,book(A,np.where(U,np.nanmean([r[k] for k in ks],0),np.nan),Rr,20,4)[0])
