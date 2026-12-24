"""Every version on both boards in one account: round 20's scores (sue, four, mix), the refitted ones (pos, fm) and their blends with the mix; monthly control or publication day. Saves daily returns for the chains."""
from sim import *; import pickle,sys
d=load(); W=pickle.load(open(H/'data/learn2_w.pkl','rb')); b={'both':None,'sii':0,'otc':1}[sys.argv[1]]; sp=sys.argv[2]=='day'; mult=float(sys.argv[3]) if len(sys.argv)>3 else 1.; f=H/f"data/main_{sys.argv[1]}_{sys.argv[2]}{'_2x' if mult==2 else ''}.pkl"; out={}
mw=np.array([1/6 if k in('sue','rec','acc1','yoy','ep','mom6') else 0 for k in FL]); u=lambda v:v/np.linalg.norm(v)
for Y in W:
    if W[Y]: W[Y]['blend']=u(W[Y]['fm'])+u(mw); W[Y]['blendp']=u(W[Y]['pos'])+u(mw)
o=orders(d,b,speed=sp,kinds=('sue','four','mix','pos','fm','blend','blendp'),W=W,top=330)
for k in o:
    for K in(10,20,40):
        for kp in(1,2,4,8):
            r,tn,_=book(d,o[k],K,kp,mult=mult,detail=True); out[(k,K,kp)]=(r,tn)
    print(sys.argv[1:],k,' '.join('%d/%d:%.1f/%.2f/%.0f'%((K,kp)+stat(np.where(d.y>=2014,out[(k,K,kp)][0],np.nan))) for K in(10,20,40) for kp in(1,2,4,8)),flush=True)
pickle.dump((d.days,d.y,out),open(f,'wb'))
