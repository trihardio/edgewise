"""The second board's book of round 20 with and without the P/E fact it was missing: same months, same choice procedure, and 60 random facts of the same kind (P/E shuffled between names) as the luck check."""
import os,sys,pathlib,numpy as np,pandas as pd,pickle,warnings; warnings.simplefilter('ignore')
H=pathlib.Path(__file__).resolve().parent; REV=H.parents[1]/'round20/review_asia_stocks'; os.chdir(REV); sys.path.insert(0,str(REV)); sys.argv=['x']
import core
A,G,K,R,U,S=pickle.load(open(H/'data/m_otc.pkl','rb')); y=pd.to_datetime(A['ent']).year.values; rk={k:core.rank(G[k],U) for k in('sue','rec','acc1','yoy','ep','mom6')}; m4=[rk[k] for k in('sue','rec','acc1','yoy')]
def run(mix,vers=core.VERS):
    SS={'sue':S['sue'],'four':S['four'],'mix':np.where(U,mix,np.nan)}; rets={v:core.book(A,SS[v[0]],R,v[1],v[2])[0] for v in vers}; return rets
no=np.nanmean(m4+[rk['mom6']],0); wi=np.nanmean(m4+[rk['ep'],rk['mom6']],0); r0,r1=run(no),run(wi); c=[]
for tag,r in(('without P/E',r0),('with P/E',r1)):
    x,ch=core.chain(r,A,2012,2015); s=core.stat(x); c.append(x); print(tag,'chain %.1f/%.2f/%.0f'%(s['cagr'],s['sh'],s['dd']),core.years(x,A),'2027',ch[2027]); print('  mix versions',{v[1:]:'%.1f/%.2f'%((lambda z:(z['cagr'],z['sh']))(core.stat(np.where(y>=2015,r[v],np.nan)))) for v in core.VERS if v[0]=='mix'})
d=[(np.nanmean(r1[v]-r0[v])*12*100) for v in core.VERS if v[0]=='mix']; z=np.nanmean([r1[v]-r0[v] for v in core.VERS if v[0]=='mix'],0); z=z[np.isfinite(z)]; print('mean gain over the nine mix versions, points a year',round(np.mean(d),2),'t',round(z.mean()/z.std()*len(z)**.5,2)); rng=np.random.default_rng(0); L=[]
VV=[v for v in core.VERS if v[0]=='mix']
for q in range(40):
    e=rk['ep'].copy()
    p=rng.permutation(e.shape[1]); 
    for t in range(len(e)): j=np.where(np.isfinite(e[t]))[0]; o=np.argsort(p[j]); e[t][j]=np.sort(e[t][j])[np.argsort(o)] if len(j) else e[t][j]
    r=run(np.nanmean(m4+[e,rk['mom6']],0),VV); L.append(np.mean([np.nanmean(r[v]-r0[v])*1200 for v in VV]))
print('persistent random fact instead of P/E: mean',round(np.mean(L),2),'best',round(max(L),2),'share above the real one',np.mean(np.array(L)>=np.mean(d)))
