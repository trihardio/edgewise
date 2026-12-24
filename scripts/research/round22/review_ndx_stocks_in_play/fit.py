"""Own yearly refits. usage: fit.py day|day2|night Y0 Y1 (day2 adds the gap of the average name and of the wild names, the raw price, and a target against the day's average). Writes data/{side}_{year}.npz with trees and ridge weights, and predictions data/pr_{side}_{year}.parquet"""
import sys,ctypes,time,numpy as np,pandas as pd
from pathlib import Path
import pyarrow.parquet as pq
H=Path(__file__).resolve().parent; D=H/'data'; lib=ctypes.CDLL(str(D/'gb.dylib')); P=ctypes.c_void_p
lib.fit.argtypes=[P,P,ctypes.c_long,ctypes.c_int,ctypes.c_int,ctypes.c_int]+[ctypes.c_double]*3+[ctypes.c_int,ctypes.c_uint,P,P,P]; lib.pred.argtypes=[P,ctypes.c_long,ctypes.c_int,ctypes.c_int,P,P,P,P]
T,DP,B,RB=300,5,64,20
HAB=['i5','i20','i60','i250','g5','g20','g60','g250','rv','rng','clv','r1','r5','r20','hh','plow','pday','atr','adv','k8','er','m20','mv']
def day_x(x,gap):
    """facts at 09:27 for a given gap; everything else is of yesterday"""
    g=gap-x.sg.values; return np.column_stack([g,g/x.atr.values,x.sg.values,x.d.dt.dayofweek.values,x.d.dt.day.values]+[x[a].values for a in HAB]).astype('float32')
NIGHT=['rv0','rng0','clv0','ret0','day0','low0','r5n','r20n','hhn','i5','i20','i60','i250','g5','g20','g60','g250','atr','adv','k8','er','m20','mv','gap','sday','sg']
def day2_x(x,gap): return np.column_stack([day_x(x,gap),x.mg.values,x.hg.values,(gap-x.hg.values)/x.atr.values,x.raw.values]).astype('float32')
def night_x(x): return np.column_stack([x[a].values for a in NIGHT]+[x.d.dt.dayofweek.values,x.d.dt.day.values]).astype('float32')
def codes(X,edges): return np.stack([np.searchsorted(e,np.nan_to_num(X[:,i],nan=-9e9),side='left').astype('uint8') for i,e in enumerate(edges)])
def mk_edges(X,b):
    out=[]
    for i in range(X.shape[1]):
        a=X[:,i]; a=a[np.isfinite(a)]; e=np.unique(np.quantile(a,np.arange(1,b)/b)); out.append(e.astype('float32'))
    return out
def gb_fit(C,y,seed=1,nt=4):
    nf,n=C.shape; M=1<<DP; f=np.zeros(T*(M-1),'int32'); b=f.copy(); v=np.zeros(T*M); y=np.ascontiguousarray(y,'float32'); C=np.ascontiguousarray(C)
    lib.fit(C.ctypes.data,y.ctypes.data,n,nf,T,DP,0.05,200.,2000.,nt,seed,f.ctypes.data,b.ctypes.data,v.ctypes.data); return f,b,v
def gb_pred(C,m):
    C=np.ascontiguousarray(C); o=np.zeros(C.shape[1],'float32'); lib.pred(C.ctypes.data,C.shape[1],T,DP,m[0].ctypes.data,m[1].ctypes.data,m[2].ctypes.data,o.ctypes.data); return o
def dums(C): # one-hot of the ridge bins
    n=C.shape[1]; Z=np.zeros((n,C.shape[0]*RB+1),'float32'); Z[:,-1]=1; r=np.arange(n)
    for i in range(C.shape[0]): Z[r,i*RB+C[i].astype(int)]=1
    return Z
def ridge_pred(C,w): return np.concatenate([dums(C[:,i:i+100000])@w for i in range(0,C.shape[1],100000)]) if C.shape[1] else np.zeros(0)
def prep(side):
    import duckdb
    cols='sym,d,o,h,l,c,v,pc,no,adv,atr,raw,sg,so,sc,sno,sday,m20,mv,k8,er,gap,oc,nq,'+','.join(a for a in HAB if a not in('adv','atr','k8','er','m20','mv'))
    return cols
def load(side,y0,y1):
    x=pq.read_table(D/'p.parquet',columns=prep(side).split(','),filters=[('d','>=',pd.Timestamp(f'{y0}-01-01')),('d','<',pd.Timestamp(f'{y1+1}-01-01'))]).to_pandas()
    if side=='day2': x['mg']=x.groupby('d').gap.transform('median'); x['hg']=x.d.map(x[x.atr>.05].groupby('d').gap.mean())
    if side=='night':
        a=x.atr*x.pc; x['rng0']=((x.h-x.l)/a); x['clv0']=(x.c-x.l)/(x.h-x.l).replace(0,np.nan); x['ret0']=(x.c/x.pc-1)/x.atr; x['day0']=x.oc/x.atr; x['low0']=x.l/x.pc-1; x['rv0']=x.c*x.v/x.adv
        x['r5n']=(1+x.r5)*x.c/x.pc-1; x['r20n']=(1+x.r20)*x.c/x.pc-1; x['hhn']=(1+x.hh)*x.c/x.pc-1
    return x
def target(side,x):
    e=(x.oc-x.sday) if side!='night' else (x.no/x.c-1)-(x.sno/x.sc-1)
    y=(e/x.atr).clip(-4,4)
    return (y-y.groupby(x.d).transform('mean') if side=='day2' else y).values.astype('float32')
if __name__=='__main__':
    side,Y0,Y1=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); fx=(lambda x,g=None:day_x(x,x.gap.values if g is None else g)) if side=='day' else (lambda x,g=None:day2_x(x,x.gap.values if g is None else g)) if side=='day2' else (lambda x,g=None:night_x(x))
    X0=fx(load(side,2010,2012)); E=mk_edges(X0,B); Q=mk_edges(X0,RB); del X0; nf=len(E)
    C,yy=[],[]; G=np.zeros((nf*RB+1,)*2); b=np.zeros(nf*RB+1); rng=np.random.default_rng(5)
    for yr in range(2010,Y1+1):
        t0=time.time(); x=load(side,yr,yr); X=fx(x); y=target(side,x)
        if yr>=Y0:
            A=np.concatenate(C,1); m=gb_fit(A,np.concatenate(yy)); del A
            w=np.linalg.solve(G+np.diag(np.r_[np.full(nf*RB,300.),1e-3]),b).astype('float32')
            np.savez(D/f'{side}_{yr}.npz',f=m[0],b=m[1],v=m[2],w=w,E=np.array(E,object),Q=np.array(Q,object))
            o=x[['sym','d']].copy(); o['t0'],o['r0']=gb_pred(codes(X,E),m),ridge_pred(codes(X,Q),w)
            if side!='night':
                for k,sd in (('1',.11),('2',.19)):
                    e=rng.normal(size=len(x)).astype('float32')*sd*x.atr.values; X=fx(x,x.gap.values+e); o['e'+k]=e; o['t'+k],o['r'+k]=gb_pred(codes(X,E),m),ridge_pred(codes(X,Q),w)
            o.to_parquet(D/f'pr_{side}_{yr}.parquet',index=False); k=np.isfinite(y)
            print(yr,'train',sum(map(len,yy)),'test',len(x),'corr tree',np.corrcoef(o.t0[k],y[k])[0,1].round(4),'ridge',np.corrcoef(o.r0[k],y[k])[0,1].round(4),round(time.time()-t0),'s',flush=True); X=fx(x)
        k=np.isfinite(y); X=X[k]; y=y[k]; C.append(codes(X,E)); yy.append(y); c=codes(X,Q)
        for i in range(0,len(y),50000): Z=dums(c[:,i:i+50000]); G+=Z.T@Z; b+=Z.T@y[i:i+50000]
