"""Independent rebuild of Leveraged Engine A/B from the written rule, own download (dl.py). No lab imports."""
import numpy as np, pandas as pd, itertools, functools, io, urllib.request
A=['QQQ','SMH','SPY','TLT','GLD']; FUND=dict(QQQ='TQQQ',SMH='SOXL',SPY='UPRO',TLT='TMF',GLD='UGL'); LEV=dict(QQQ=3,SMH=3,SPY=3,TLT=3,GLD=2)
FEE=dict(TQQQ=.0084,SOXL=.0076,UPRO=.0091,TMF=.0106,UGL=.0095)
raw=pd.read_parquet('data/raw.parquet')
idx=raw['Close']['^GSPC'].dropna().index
def F(f,t): return raw[f][t].reindex(idx)
fred=pd.read_parquet('../us_leverage/data/fred.parquet')
dtb3=fred['DTB3'].reindex(idx.union(fred.index)).ffill().reindex(idx)/100; dff=fred['DFF'].reindex(idx.union(fred.index)).ffill().reindex(idx)/100
gap=pd.Series(idx,idx).diff().dt.days.fillna(1)
cash=(dtb3.shift(1)*gap/360).fillna(0); fin=(dff.shift(1)*gap/360).fillna(0)
def bars(etf,proxy):
    """close-close total return, overnight and intraday legs, adjusted high/low, ETF first, proxy before it"""
    out={}
    for t in (etf,proxy):
        if t is None: continue
        c,a,o,h,l=[F(f,t) for f in ('Close','Adj Close','Open','High','Low')]
        o=o.where((o>0)&(o<=h*1.0001)&(o>=l*.9999))
        cc=a.pct_change(fill_method=None); intr=(c/o-1); intr=intr.where(o.notna())
        on=(1+cc)/(1+intr)-1
        ibs=((c-l)/(h-l)).where(h>l,.5)
        out[t]=pd.DataFrame(dict(cc=cc,on=on,intr=intr,ibs=ibs,c=a))
    x=out[etf]
    if proxy:
        s=x.cc.first_valid_index(); p=out[proxy]; x=pd.concat([p[p.index<s],x[x.index>=s]])
    x.loc[x.on.isna()&x.cc.notna(),['intr']]=0; x['on']=x.on.fillna(x.cc)
    return x
B={t:bars(t,p) for t,p in dict(QQQ='^NDX',SMH='^SOX',SPY='^GSPC',TLT='VUSTX',GLD='GC=F').items()}
CC=pd.DataFrame({t:B[t].cc for t in A}); ON=pd.DataFrame({t:B[t].on for t in A}); IN=pd.DataFrame({t:B[t].intr for t in A}); IBS=pd.DataFrame({t:B[t].ibs for t in A})
for t in A:  # holes inside a series count as flat
    s=CC[t].first_valid_index(); 
    for d in (CC,ON,IN): d.loc[s:,t]=d.loc[s:,t].fillna(0)
P=(1+CC).cumprod()
# funds: real where listed, built before that
def fund(t):
    f,L=FUND[t],LEV[t]; b=bars(f,None)
    cost=(L-1)*fin*1.0+(L-1)*.004*gap/365+FEE[f]*gap/365
    son=L*ON[t]-cost; sc=(1+CC[t]*L-cost); sin=sc/(1+son)-1
    s=b.cc.first_valid_index(); real=idx>=s
    on=son.where(~real,b.on); it=sin.where(~real,b.intr)
    return on.fillna(0),it.fillna(0),(1+son)*(1+sin)-1,b.cc
FO,FI,SYN,REALCC={}, {}, {}, {}
for t in A: FO[t],FI[t],SYN[t],REALCC[t]=fund(t)
FO=pd.DataFrame(FO);FI=pd.DataFrame(FI)
ew=lambda r,n: r.ewm(span=n,min_periods=20).std()*np.sqrt(252)
V32=ew(CC,32); V60=ew(CC,60)
cumcash=(1+cash).cumprod()
def mom(ns): return sum(P/P.shift(n)-cumcash.div(cumcash.shift(n)).values.reshape(-1,1) if False else (P/P.shift(n)).sub(cumcash/cumcash.shift(n),axis=0) for n in ns)/len(ns)
MOM=dict(m252=mom([252]),all=mom([21,63,126,252]),mid=mom([63,126]),slow=mom([126,252]))
SETS=[A,['QQQ','SMH','SPY','GLD'],['QQQ','TLT','GLD']]
wk=pd.Series(idx.to_period('W'),idx); first=(wk!=wk.shift(1)).values
def cov(span=32):
    c={}; 
    for a,b in itertools.combinations_with_replacement(A,2): c[a,b]=c[b,a]=(CC[a]*CC[b]).ewm(span=span,min_periods=20).mean()*252
    return c
C=cov()
def bookvol(w):
    v=sum(w[a]*w[b]*C[a,b].fillna(0) for a in A for b in A); return np.sqrt(v.clip(lower=0))
def rotation():
    tot=0
    for m,S,k in itertools.product(MOM,SETS,(1,2,9)):
        s=MOM[m][S]; s=s.where(s>0); rk=s.rank(axis=1,ascending=False); w=(1/V60[S]).where(rk<=k)
        w=w.div(w.sum(axis=1),axis=0).fillna(0)
        w=w.where(pd.Series(first,idx),np.nan).ffill().fillna(0).reindex(columns=A,fill_value=0)
        v=bookvol(w); tot=tot+w.mul((.2/v).where(v>0).fillna(0),axis=0)
    return tot/36
def rsi2(p):
    d=p.diff(); u=d.clip(lower=0).ewm(alpha=.5,adjust=False).mean(); n=(-d.clip(upper=0)).ewm(alpha=.5,adjust=False).mean(); return 100*u/(u+n)
def dips():
    w=pd.DataFrame(0.,idx,A)
    for t in ('QQQ','SMH','SPY'):
        i=IBS[t]; sc=.5*((i<.1)*1.+(i<.2)+(i<.3))/3+.5*((i<.2)&(rsi2(P[t])<20))
        w[t]=(sc*(.2/V32[t]).clip(upper=2)).fillna(0)
    return w
def norm(w,t0='1995-01-01'):
    r=(w.shift(1)*CC).sum(axis=1); r=r[r.index>=t0]; s=r.expanding(252).std()*np.sqrt(252)
    return w.mul((.2/s.shift(1)).reindex(idx),axis=0).fillna(0)
@functools.cache
def parts(): return norm(rotation()),norm(dips())
def book(target,cap=.6,step=.2):
    """target index exposure -> capped, stepped exposure held"""
    v=bookvol(target); t=target.mul((cap/v).clip(upper=1).fillna(1),axis=0)
    capi=sum(t[a].abs()/LEV[a] for a in A); t=t.mul((1/capi).clip(upper=1).fillna(1),axis=0)
    x=t.values.copy(); h=np.zeros(5); o=np.zeros_like(x)
    for i in range(len(x)):
        for j in range(5):
            if abs(x[i,j]-h[j])>step or (x[i,j]==0 and h[j]!=0): h[j]=x[i,j]
        o[i]=h
    # stepping can push capital a little over 100%: scale back
    c=(o/np.array([LEV[a] for a in A])).sum(1); o=o/np.maximum(c,1)[:,None]
    return pd.DataFrame(o,idx,A)
def run(E,cost=.0005,lev=True,fill='open',lag=1):
    """E decided at close t; traded at open t+1. Fund weights drift ignored inside the day, trades charged on weight change vs drifted weight."""
    L=np.array([LEV[a] if lev else 1 for a in A]); W=(E/L).shift(lag).fillna(0).values; Wp=(E/L).shift(lag+1).fillna(0).values
    on,it=(FO.values,FI.values) if lev else (ON.fillna(0).values,IN.fillna(0).values)
    c=cash.values
    if fill=='open':
        r1=(Wp*on).sum(1)+(1-Wp.sum(1))*c
        r2=(W*it).sum(1)
        r=(1+r1)*(1+r2-cost*np.abs(W-Wp).sum(1))-1
    else:
        full=(1+on)*(1+it)-1; r=(Wp*full).sum(1)+(1-Wp.sum(1))*c-cost*np.abs(W-Wp).sum(1)
    return pd.Series(r,idx)
def stats(r):
    n=len(r)/252; g=(1+r).prod()**(1/n)-1; c=cash.reindex(r.index); x=r-c; e=(1+r).cumprod()
    return dict(cagr=round(100*g,1),sharpe=round(x.mean()/x.std()*252**.5,2),dd=round(100*(1-e/e.cummax()).max(),1),vol=round(100*r.std()*252**.5,1))
yearly=lambda r:(100*((1+r).groupby(r.index.year).prod()-1)).round(1).to_dict()
if __name__=='__main__':
    for t in A:
        d=pd.DataFrame({'s':SYN[t],'r':REALCC[t]}).dropna(); print(FUND[t],'synthetic vs real ann',round(252*100*(d.s-d.r).mean(),2),'corr',round(d.corr().iloc[0,1],4))
    R,D=parts(); T=(R+D)/2
    r=run(book(T*3)); s=r['2004':]
    print('fixed size3 2004+',stats(s)); print(yearly(s))
    lab=pd.read_csv('../us_leverage/returns_leveraged_engine_A.csv',index_col=0,parse_dates=True).ret
    print('lab',stats(lab),lab.index[0],lab.index[-1]); z=pd.concat([s,lab],axis=1).loc['2009':].dropna(); print('corr 2009+',z.corr().iloc[0,1])
    r.to_frame('ret').to_csv('mine_fixed3.csv')
