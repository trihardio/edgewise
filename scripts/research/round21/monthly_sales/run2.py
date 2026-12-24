"""Is the daily simulator sound? Trade only on round 20's entry days and compare with the reviewer's own monthly book by month; then the same with daily trading."""
from sim import *; import pickle,os,sys
d=load(); W=pickle.load(open(H/'data/learn2_w.pkl','rb')); ent=set(d.entix[d.entix<d.T].tolist()); REV=H.parents[1]/'round20/review_asia_stocks'; sys.path.insert(0,str(REV)); os.chdir(REV); sys.argv=['x']; import core
for b,bi in(('sii',0),('otc',1)):
    A,G,K,R,U,S=pickle.load(open(H/f'data/m_{b}.pkl','rb')); o=orders(d,bi,speed=False,kinds=('mix',),W=None)
    for K_,kp in((20,4),(40,2)):
        a=core.book(A,S['mix'],R,K_,kp,fill_next=True)[0]; y=pd.to_datetime(A['ent']).year.values; a14=np.where(y>=2014,a,np.nan); s=core.stat(a14); print(b,K_,kp,'reviewer book %.1f/%.2f/%.0f'%(s['cagr'],s['sh'],s['dd']),core.years(a14,A))
        for tag,on in(('entry days only',ent),('any day',None)):
            r=book(d,o['mix'],K_,kp,only=on); q=np.where(d.y>=2014,r,np.nan); print(b,K_,kp,tag,'%.1f/%.2f/%.0f'%stat(q),years(q,d.y),flush=True)
            if on: z=pd.Series(r,pd.to_datetime(d.days)); e=np.cumprod(1+np.nan_to_num(r)); 
