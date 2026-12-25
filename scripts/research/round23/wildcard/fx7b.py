from fxlib import *
R=np.load(H/'data/fx7_R.npy'); m=pd.read_parquet(H/'data/fx7_meta.parquet'); K=pd.read_parquet(H/'data/fx7_kind.parquet'); B=K.index; Y=B.year.values
yrs=np.arange(2002,2027); cost=2*m.c.values
# sums by rule, kind, year
N=np.zeros((len(K.columns),len(m),len(yrs)));S=N.copy();Q=N.copy()
for i,k in enumerate(K):
    for j,y in enumerate(yrs):
        x=R[:,K[k].values&(Y==y)]; N[i,:,j]=np.isfinite(x).sum(1); S[i,:,j]=np.nansum(x,1); Q[i,:,j]=np.nansum(x**2,1)
print('cells',N.shape[0]*N.shape[1]*2)
def book(tmin,ntop,mult=1.,y0=2009,sel=1.):
    out=pd.Series(0.,B[Y>=y0]); picks={}
    for y in range(y0,2027):
        j=yrs<y; n=N[:,:,j].sum(2); s=S[:,:,j].sum(2); q=Q[:,:,j].sum(2)
        with np.errstate(all='ignore'):
            mu=s/n; sd=np.sqrt(q/n-mu**2); net=np.abs(mu)-cost*sel; t=np.where(n>60,net/sd*np.sqrt(n),-9)
        order=np.argsort(-t.ravel()); sel_=[]; used={}
        for o in order:
            if t.ravel()[o]<tmin or len(sel_)>=ntop: break
            a,b=np.unravel_index(o,t.shape)
            key=(m.p[b],K.columns[a]) ; used[key]=used.get(key,0)+1
            if used[key]<=2: sel_.append((a,b,np.sign(mu[a,b]),t[a,b]))
        d=pd.Series(0.,B[Y==y])
        for a,b,sg,_ in sel_:
            x=np.nan_to_num(R[b,Y==y]*sg-cost[b]*mult*(np.isfinite(R[b,Y==y])))*K.iloc[:,a].values[Y==y]; d+=x/len(sel_)
        out[d.index]=d/1e4; picks[y]=sel_
    return out,picks
from fx6 import stat,yearly
for tmin in (1.5,2.5,3.5):
    for ntop in (5,15,40):
        for mult in (1,2):
            y,p=book(tmin,ntop,mult); print(stat(y,f't>{tmin} top{ntop} cost{mult}x'))
        print('   ',yearly(book(tmin,ntop)[0]),'rules',[len(p[k]) for k in (2009,2015,2020,2026)])
y,p=book(1.5,15)
for yy in (2012,2019,2026): print(yy,[(m.p[b],K.columns[a],m.z[b],m.a[b],m.b[b],int(s),round(t,1)) for a,b,s,t in p[yy][:8]])
