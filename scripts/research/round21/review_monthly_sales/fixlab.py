"""The lab's own code with one fault repaired at a time (its folder is only read)."""
import sys,inspect; sys.path.insert(0,'../monthly_sales'); import numpy as np,pandas as pd,pickle,sim as LS,lots as LL
from pathlib import Path
which=sys.argv[1]; H=LS.H
d=LS.load(); f=np.load('data/lab_rawfactor.npy'); yahoo=d.RO.copy()
src=inspect.getsource(LS.orders)
if which in('late','all','close','noid'):
    a="B=np.minimum(B,d.entix[:,None])"; assert src.count(a)==1
    src=src.replace(a,"late=(bb>d.entix[:,None])&speed; B=np.where(late,B,np.minimum(B,d.entix[:,None]))")
ns=dict(LS.__dict__); exec(src,ns); orders=ns['orders']
if which in('raw','all','close','noid'): d.RO=d.RO*f
if which in('stale','all','close','noid'):
    s=np.zeros(d.O.shape,bool); s[1:]=(yahoo[1:]==d.RC[1:])&(d.RC[1:]==d.RC[:-1]); d.O=np.where(s,np.nan,d.O)
if which=='close':   # fill at the close of the same day instead of the open, all repairs in
    lim=np.where(d.days>=np.datetime64('2015-06-01'),.10,.07)[:,None]; pc=np.vstack([np.full(d.N,np.nan),d.RC[:-1]]); d.up=d.RC>=pc*(1+lim)*.995; d.dn=d.RC<=pc*(1-lim)*1.005; d.O=np.where(np.isfinite(d.O),d.C,np.nan); d.RO=d.RC*f
if which=='noid':    # no early buys at all before 2016, where old notice ids and moments do not line up
    d.buy[[i for i,m in enumerate(d.months) if m<'2016-01']]=-1
W=pickle.load(open(H/'data/learn2_w.pkl','rb')); mw=np.array([1/6 if k in('sue','rec','acc1','yoy','ep','mom6') else 0 for k in LS.FL]); u=lambda v:v/np.linalg.norm(v)
for Y in W: W[Y]['blend']=u(W[Y]['fm'])+u(mw); W[Y]['blendp']=u(W[Y]['pos'])+u(mw)
ks=('sue','four','mix','pos','fm','blend','blendp'); o=orders(d,None,speed=True,kinds=ks,W=W,top=330)
VS=[(k,K,p) for k in ks for K in(10,20,40) for p in(1,2,4,8)]
g=lambda x:'%.1f/%.2f/%.0f'%LS.stat(x); cut=lambda R:{v:np.where(d.y>=2013,r,np.nan) for v,r in R.items()}
R={v:LS.book(d,o[v[0]],v[1],v[2]) for v in VS}; r,ch=LS.chain(cut(R),d.y,2015); print(which,'fractional chain',g(r),LS.years(r,d.y),flush=True)
L={v:LL.lbook(d,o[v[0]],v[1],v[2],lot=1000,acct=3.2e6) for v in VS}; x=np.full(d.T,np.nan)
for Y in range(2015,2027): x[d.y==Y]=L[ch[Y]][d.y==Y]
print(which,'WHOLE LOTS, choice as the lab',g(x),LS.years(x,d.y)); x2,ch2=LS.chain(cut(L),d.y,2015); print(which,'whole lots, choice made on whole-lot books',g(x2),LS.years(x2,d.y)); print({Y:'/'.join(map(str,v)) for Y,v in ch.items()}); print({Y:'/'.join(map(str,v)) for Y,v in ch2.items()})
for nm,k in(('2x costs',dict(mult=2.)),('0.5% worse',dict(slip=.005)),):
    z=np.full(d.T,np.nan)
    for v in set(ch[Y] for Y in range(2015,2027)):
        q=LL.lbook(d,o[v[0]],v[1],v[2],lot=1000,acct=3.2e6,**k)
        for Y in range(2015,2027):
            if ch[Y]==v: z[d.y==Y]=q[d.y==Y]
    print(which,nm,g(z),LS.years(z,d.y))
s=pd.Series(x,index=pd.DatetimeIndex(d.days)).dropna(); s.to_pickle(f'data/fixlab_{which}.pkl'); a=np.array([LS.stat(np.where(d.y>=2015,L[v],np.nan)) for v in VS]); print('all 84 fixed versions, whole lots: median %.1f/%.2f, range %.1f to %.1f'%(np.median(a[:,0]),np.median(a[:,1]),a[:,0].min(),a[:,0].max()))
