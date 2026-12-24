"""Blend of the old mix and the refitted score (equal ranks), fixed in advance as 'half and half'; paired monthly comparison with the old mix at the same K and keep."""
from sim import *; import pickle,sys
d=load(); W=pickle.load(open(H/'data/learn2_w.pkl','rb')); sp=sys.argv[1]=='day'
def extra(d,t,live,rk,mon,a,b):
    return {}
import sim
o0=orders.__globals__
# scores blended inside orders through W: append a pseudo-weight 'blend' = refitted weights / their spread + old mix weights / their spread
mw=np.array([1/6 if k in('sue','rec','acc1','yoy','ep','mom6') else 0 for k in FL])
for Y in W:
    if W[Y]: W[Y]['blend']=W[Y]['fm']/np.linalg.norm(W[Y]['fm'])+mw/np.linalg.norm(mw); W[Y]['blendp']=W[Y]['pos']/np.linalg.norm(W[Y]['pos'])+mw/np.linalg.norm(mw)
o=orders(d,None,speed=sp,kinds=('blend','blendp','mix'),W=W); mo=pd.to_datetime(d.days).to_period('M'); out={}
for K,kp in((10,4),(20,2),(20,4),(40,2),(40,4)):
    base=None
    for k in('mix','blend','blendp'):
        r=book(d,o[k],K,kp); out[(k,K,kp)]=r; q=np.where(d.y>=2014,r,np.nan); M_=pd.Series(np.log1p(q)).groupby(mo).sum(min_count=10).dropna()
        if k=='mix': base=M_; t=''
        else: z=(M_-base).dropna(); t='less mix: %.1f points a year, t %.1f'%(z.mean()*1200,z.mean()/z.std()*len(z)**.5)
        print(sys.argv[1],k,K,kp,'%.1f/%.2f/%.0f'%stat(q),t,years(q,d.y),flush=True)
pickle.dump((d.days,d.y,out),open(H/f'data/ens_{sys.argv[1]}.pkl','wb'))
