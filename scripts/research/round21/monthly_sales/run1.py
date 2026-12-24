"""Same daily simulator, same data: monthly control against buying on the first open after each notice, for the old scores and the learned ones."""
from sim import *; import pickle,sys
d=load(); W=pickle.load(open(H/'data/learn2_w.pkl','rb')); W[2012]=W.get(2012); st=np.isfinite(d.stamp)|(d.buy>0); hasm=np.array([st[m].sum()>300 for m in range(d.M)]); print('months with notices',hasm.sum(),'of',d.M); out={}
nb={'sii':0,'otc':1,'both':None}
for b in sys.argv[1].split(','):
    for sp in(False,True):
        o=orders(d,nb[b],speed=sp,kinds=('mix','pos','fm'),W=W)
        for k in o:
            for K,kp in((20,4),(40,2),(20,2),(10,4)):
                r,tn,_=book(d,o[k],K,kp,detail=True); out[(b,sp,k,K,kp)]=r; q=d.y>=2014; s=stat(np.where(q,r,np.nan)); print(b,'publish day' if sp else 'monthly    ',k,K,kp,'%.1f/%.2f/%.0f'%s,'turn',round(tn,1),years(np.where(q,r,np.nan),d.y),flush=True)
pickle.dump(out,open(H/f'data/run1_{sys.argv[1]}.pkl','wb'))
