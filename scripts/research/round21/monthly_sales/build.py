"""Daily arrays for both Taiwanese boards + monthly sales facts + the moment each sales figure was readable -> data/tw.npz
Prices: Yahoo daily (round 20's 1,413 names + dl_px.py's), adjusted for splits and dividends (21% of each dividend is taken off). Facts: core.py of round 20's reviewer, dead names' FinMind sales in."""
import os,sys,pathlib,numpy as np,pandas as pd
H=pathlib.Path(__file__).resolve().parent; REV=H.parents[1]/'round20/review_asia_stocks'; os.chdir(REV); sys.path.insert(0,str(REV)); sys.argv=['x']
import core; from dead import fm; sys.path.insert(0,str(H)); import facts2; NEW=('gapfast','ssd','st2','y3','y12','cons','lny','rec60')
Y=REV.parent/'asia_stocks/data/tw/yahoo'; P2=H/'data/px'
def load(c):
    for d in(P2,Y):
        f=d/f'{c}.parquet'
        if f.exists():
            x=pd.read_parquet(f)
            if len(x)>50: return x[(x.c>0)&(x.o>0)&(x.a>0)]
    f=H/f'data/pxfm/{c}.parquet'
    if f.exists():   # raw prices: the exchange's own dividend and capital-cut factors make the adjusted close
        x=pd.read_parquet(f); x=x[(x.c>0)&(x.o>0)]
        if len(x)>50:
            g=EV[EV.code==c]; k=np.zeros(len(x)); j=np.searchsorted(x.index.values,g.date.values); q=j<len(x); np.add.at(k,j[q],np.log((g.prev/g.ref).values[q])); x['a']=x.c*np.exp(np.cumsum(k)); return x[['c','o','a']]
EV=core.events()
S={}
for b in('sii','otc'):
    A=core.panel(b,extra_rev=fm()); f=core.facts(A); S[b]=(A,f)
months=[str(p) for p in pd.period_range('2012-01','2026-12',freq='M')]; M=len(months)   # month of publication
codes=sorted({c for b in S for c,ok in zip(S[b][0]['codes'],(np.nan_to_num(S[b][0]['V'])>=1e7).any(0)) if ok}); px={c:x for c in codes if (x:=load(c)) is not None and x.index[-1]>=pd.Timestamp('2012-06-01')}
codes=[c for c in codes if c in px]; N=len(codes); ci={c:i for i,c in enumerate(codes)}; cnt=pd.concat([pd.Series(1,index=px[c].index) for c in codes[::7]]).groupby(level=0).sum(); days=cnt[(cnt>cnt.rolling(60,min_periods=1).max()*.5)].index; days=days[(days>='2012-01-01')&(days<='2026-12-23')]; T=len(days); print('days',T,'names',N)
ev=core.events(); ev=ev[(ev.k=='div')&(ev.prev>ev.ref)]; tax={c:g for c,g in ev.groupby('code')}
O=np.full((T,N),np.nan,np.float32); C=O.copy(); RO=O.copy(); RC=O.copy()
for c,i in ci.items():
    x=px[c]; x=x[~x.index.duplicated()].reindex(days); a=x.a/x.c; 
    if c in tax:   # a fifth of the cash dividend goes to the tax man; stock dividends are taxed here too (against us)
        g=tax[c]; k=np.zeros(T); j=np.searchsorted(days.values,g.date.values); m=j<T; np.add.at(k,j[m],np.log(1-.21*np.minimum((g.prev-g.ref)/g.prev,.12).values[m])); a=a*np.exp(np.cumsum(k))
    O[:,i]=x.o*a; C[:,i]=x.c*a; RO[:,i]=x.o; RC[:,i]=x.c
G={k:np.full((M,N),np.nan,np.float32) for k in('sue','rec','acc1','yoy','V','pe','board','rev','C0')+NEW}
for bi,b in enumerate(('sii','otc')):
    KK=facts2.new(*S[b])
    A,f=S[b]; ix=[ci.get(c,-1) for c in A['codes']]; ix=np.array(ix); ok=ix>=0; row={m:i for i,m in enumerate(A['fms'])}
    pr={p:i for i,p in enumerate(A['per'])}
    for m,mm in enumerate(months):
        if mm not in row: continue
        t=row[mm]; li=np.isfinite(A['C'][t])&ok
        for k in('sue','rec','acc1','yoy'): G[k][m,ix[li]]=f[k][t][li]
        for k in NEW: G[k][m,ix[li]]=KK[k][t][li]
        G['V'][m,ix[li]]=A['V'][t][li]; G['pe'][m,ix[li]]=A['pe'][t][li]; G['board'][m,ix[li]]=bi; G['C0'][m,ix[li]]=A['C'][t][li]
        q=pr.get(str(pd.Period(mm)-1)); 
        if q is not None: G['rev'][m,ix[li]]=A['rev'][q][li]
        G.setdefault('sig',np.full(M,np.datetime64('NaT'),'datetime64[D]')); G.setdefault('ent',np.full(M,np.datetime64('NaT'),'datetime64[D]')); G['sig'][m]=A['sig'][t].astype('datetime64[D]'); G['ent'][m]=A['ent'][t].astype('datetime64[D]')
LATE='2881 2882 2891 2885 2886 2887 2892 2880 2883 5880 2832 2850 2851 2852 2816 2867 2905 2207'.split()   # may publish until the 15th since January 2026
for c in LATE:
    if c in ci: G['sue'][[i for i,m in enumerate(months) if m>='2026-02'],ci[c]]=np.nan
f=H/'data/pe_otc.parquet'
if f.exists():
    z=pd.read_parquet(f); z=z[z.code.isin(ci)]; z['m']=z.date.dt.strftime('%Y-%m').map({m:i for i,m in enumerate(months)}); z=z.dropna(subset=['m']); r,c=z.m.astype(int).values,z.code.map(ci).values; b=G['board'][r,c]==1; G['pe'][r[b],c[b]]=np.nan_to_num(z.pe.values[b],nan=0)
# readable moment: first notice of that month's sales; T-index of the first open after it
stamp=np.full((M,N),np.nan); st=pd.read_parquet(H/'data/stamps.parquet'); st=st[st.code.isin(ci)&st['pub'].isin(months)]; mi={m:i for i,m in enumerate(months)}; stamp[st['pub'].map(mi).values,st.code.map(ci).values]=st.t.values
op=(days.values.astype('datetime64[s]').astype('int64')+3600)-1800    # 09:00 Taipei = 01:00 UTC; the notice must be out by 08:30
buy=np.where(np.isfinite(stamp),np.searchsorted(op,np.nan_to_num(stamp)),-1)
np.savez_compressed(H/'data/tw.npz',days=days.values.astype('datetime64[D]'),codes=np.array(codes),months=np.array(months),O=O,C=C,RO=RO,RC=RC,stamp=stamp,buy=buy.astype(np.int32),**G)
print('stamps by year',{y:int(np.isfinite(stamp[[i for i,m in enumerate(months) if m[:4]==y]]).sum()) for y in sorted({m[:4] for m in months})}); print('pe otc filled',np.isfinite(G['pe'][G['board']==1]).mean().round(2))
