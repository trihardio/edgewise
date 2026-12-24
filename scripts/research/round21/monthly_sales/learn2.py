"""Scores whose weights are refitted every January on earlier months only (both boards together), against round 20's fixed mix, in the reviewer's own monthly book."""
import os,sys,pathlib,numpy as np,pandas as pd,pickle,warnings; warnings.simplefilter('ignore')
H=pathlib.Path(__file__).resolve().parent; REV=H.parents[1]/'round20/review_asia_stocks'; os.chdir(REV); sys.path.insert(0,str(REV)); sys.argv=['x']
import core; from scipy.optimize import nnls
FL=['sue','rec','acc1','yoy','ep','mom6','gapfast','ssd','st2','y3','y12','cons','lny','rec60','rev1','mom12','quiet']; D={}
for b in('sii','otc'):
    A,G,K,R,U,S=pickle.load(open(H/f'data/m_{b}.pkl','rb')); X={**G,**K}; X=np.stack([core.rank(X[f],U) for f in FL],2).astype(np.float32); X=np.where(np.isfinite(X),X,.5)-.5; r=R[0]; ex=np.where(U&np.isfinite(r),r,np.nan); ex=ex-np.nanmean(ex,1,keepdims=True); D[b]=dict(A=A,R=R,U=U,S=S,X=X,ex=np.clip(ex,-.4,.6),rk=core.rank(r,U&np.isfinite(r))-.5,y=np.array([int(f[:4]) for f in A['fms']]))
def fm(b,tgt,Y):   # monthly regressions, averaged
    o=[]
    for t in np.where(D[b]['y']<Y)[0][:-1]:
        z=D[b][tgt][t]; j=np.isfinite(z)
        if j.sum()>150: x=D[b]['X'][t][j]; o.append(np.linalg.solve(x.T@x+.02*len(x)*np.eye(x.shape[1])/12,x.T@(z[j]-z[j].mean())))
    return o
new={b:{k:np.full(D[b]['U'].shape,np.nan) for k in('fm_ret','fm_rk','pos','six')} for b in D}; W={}
SIX=[FL.index(k) for k in('sue','rec','ep','gapfast','cons','rev1')]
for Y in range(2008,2028):
    w={t:np.array(fm('sii',t,Y)+fm('otc',t,Y)) for t in('ex','rk')}; W[Y]=dict(fm=w['ex'].mean(0)); P=[];Q=[]
    for b in D:
        for t in np.where(D[b]['y']<Y)[0][:-1]:
            j=np.isfinite(D[b]['ex'][t]); 
            if j.sum()>150: P.append(D[b]['X'][t][j]); Q.append(D[b]['ex'][t][j])
    P=np.concatenate(P);Q=np.concatenate(Q); nn=nnls(P.astype(float),Q.astype(float))[0]; W[Y]['pos']=nn; 
    for b in D:
        for t in np.where(D[b]['y']==Y)[0]:
            u=D[b]['U'][t]
            if not u.any(): continue
            x=D[b]['X'][t][u]; n=new[b]; n['fm_ret'][t][u]=x@w['ex'].mean(0); n['fm_rk'][t][u]=x@w['rk'].mean(0); n['pos'][t][u]=x@nn; n['six'][t][u]=x[:,SIX].mean(1)
    print(Y,'nn',{FL[i]:round(v*100,1) for i,v in enumerate(nn) if v>.002},flush=True)
pickle.dump(new,open(H/'data/learn2.pkl','wb')); pickle.dump(W,open(H/'data/learn2_w.pkl','wb'))
for b,c0 in(('sii',2009),('otc',2015)):
    d=D[b]; A=d['A']; y=pd.to_datetime(A['ent']).year.values
    for s in('mix','four','sue')+tuple(new[b]):
        S=d['S'][s] if s in d['S'] else new[b][s]; R={(s,K,k):core.book(A,S,d['R'],K,k)[0] for K in(10,20,40) for k in(1,2,4)}; X=np.array(list(R.values())); out=np.full(len(y),np.nan)
        for Y in range(c0,2027):
            q=(y<Y)&(y>=(2008 if b=='sii' else 2012)); a=X[:,q]; a=a[:,np.isfinite(a).all(0)]; out[y==Y]=X[np.argmax(a.mean(1)/a.std(1)),y==Y]
        g=lambda v:(lambda z:f"{z['cagr']:.1f}/{z['sh']:.2f}/{z['dd']:.0f}")(core.stat(v[y>=c0]))
        z={k:g(v) for k,v in R.items()}; print(b,s,'chain',g(out),'| K20k4',z[(s,20,4)],'K40k2',z[(s,40,2)],'K40k4',z[(s,40,4)],'|',core.years(np.where(y>=c0,out,np.nan),A),flush=True)
