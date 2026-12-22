"""Reviewer's own macro mix. Families rebuilt from raw ETF, auction, CFTC and curve files with my own rule versions."""
import os,sys,json
os.environ['TAG']='_t3'; sys.argv=['x','2','v']
exec(open('mybook.py').read().split("if __name__")[0])
A=pd.read_parquet(L/'etf.parquet'); A.index=pd.DatetimeIndex(A.index).normalize(); A=A[A['Close|SPY'].notna()]   # bitcoin adds weekend rows
O=lambda k,n:A[f'{k}|{n}']; bill=pd.read_parquet(L/'x_rates.parquet').DTB3.reindex(A.index).ffill().shift()/25200
def tr(n): return O('Adj Close',n).pct_change(fill_method=None)-bill
def night(n):     # close t-1 to open t, dividends added back through the adjusted close
    day=O('Close',n)/O('Open',n)-1; return (1+O('Adj Close',n).pct_change(fill_method=None))/(1+day)-1-bill
early=lambda i:np.where(i.year<2010,2.5,1.)
def vt(r,t=.10): v=((r.where(r!=0)**2).ewm(halflife=60,min_periods=60).mean())**.5; v=v.ffill(); v=v.clip(lower=.3*v.expanding(60).median()); return (t/252**.5/v).shift(2)
FAM={};PAY2={}
def add(fam,name,g,c): FAM.setdefault(fam,{})[name]=g-c; PAY2.setdefault(fam,{})[name]=g-2*c
# 1 month end: S&P and 20y bond futures before 2002-08, SPY and TLT after
fr=(chg/e['px'].shift().abs())[['SP500','US20']].set_axis(['SPY','TLT'],axis=1)
X=pd.concat([fr[:'2002-07-31'],pd.DataFrame({k:tr(k) for k in ['SPY','TLT']})['2002-08-01':]]).dropna(); per=X.index.to_period('M')
g=(1+X).groupby(per).cumprod(); dr=.6*g.SPY/(.6*g.SPY+.4*g.TLT)-.6; left=pd.Series(1,X.index).groupby(per).cumcount(ascending=False)
bd=pd.bdate_range(X.index[-1],X.index[-1]+pd.offsets.BMonthEnd(0)); left[per==per[-1]]+=len(bd)-1
for nm,s in dict(sign=-np.sign(dr),lin=-(dr/.01).clip(-2,2)).items():
    for bnd in [0,1]:
        h=s.where(left.between(1,5),0.).shift(2).fillna(0); add('rebal',f'{nm}{bnd}',h*(X.SPY-bnd*X.TLT),h.diff().abs().fillna(0)*1.5e-4*(1+bnd)*early(X.index))
# 2 CFTC: hedgers and speculators as share of open interest, usable six days after the count
code={'002602':'CORN','005602':'SOYBEAN','001602':'WHEAT','001612':'REDWHEAT','026603':'SOYMEAL','007601':'SOYOIL','073732':'COCOA','083731':'COFFEE','033661':'COTTON2','080732':'SUGAR11','057642':'LIVECOW','054642':'LEANHOG','061641':'FEEDCOW','088691':'GOLD','084691':'SILVER','085692':'COPPER','076651':'PLAT','075651':'PALLAD','067651':'CRUDE_W','022651':'HEATOIL','023651':'GAS_US','111659':'GASOILINE','099741':'EUR','097741':'JPY','096742':'GBP','232741':'AUD','090741':'CAD','092741':'CHF','095741':'MXP','112741':'NZD','13874A':'SP500','209742':'NASDAQ','042601':'US2','044601':'US5','043602':'US10','020601':'US20'}
C=pd.read_parquet(L/'cot.parquet'); C=C[C.code.isin(code)]; C['i']=C.code.map(code)
COTLAG=int(os.environ.get('COTLAG','6'))
sp=C.assign(v=(C.sl-C.ss)/C.oi).pivot_table(index='date',columns='i',values='v'); hp=C.assign(v=(C.cl-C.cs)/C.oi).pivot_table(index='date',columns='i',values='v')
zz=lambda x:(x-x.rolling(156,min_periods=52).mean())/x.rolling(156,min_periods=52).std()
SHUT=[('2013-09-24','2013-10-22',28),('2018-12-18','2019-02-26',45),('2025-09-30','2025-12-16',50)]   # counts published late in government shutdowns; lags approximate, on the safe side
def dl(x):
    d=pd.Series(COTLAG,x.index)
    if os.environ.get('COTFIX'):
        for a,b,n in SHUT: d[a:b]=n
    x=x.set_axis(x.index+pd.to_timedelta(d.values,unit='D')).sort_index(); x=x[~x.index.duplicated(keep='last')]
    return x.reindex(idx.union(x.index)).ffill(limit=12).reindex(idx).reindex(columns=names)
sigs=dict(hpress=-dl(hp.rolling(52,min_periods=40).mean()),specfade=-dl(zz(sp)),specfollow=dl(zz(sp.diff(4))),spec13=dl(zz(sp.diff(13))),hedge=dl(zz(hp)))
com=cls.isin(['Ags','OilGas','Metals'])
def book(x): 
    x=x.where(ok); a=x.abs(); size=(a.sum(axis=1).cumsum()/a.count(axis=1).cumsum()).shift(); x=x.div(size.replace(0,np.nan),axis=0).clip(-2,2); o=x.notna(); n=o.T.groupby(cls).sum().T; k=(n>0).sum(axis=1).clip(lower=1)
    w=pd.DataFrame({i:1/(k*n[cls[i]].clip(lower=1)) for i in names}); return (x*w).fillna(0)
def fut(fam,nm,x): p1=book(x); g,n=pnl(p1); add(fam,nm,g['1989':],(g-n)['1989':])
for k,x in sigs.items(): fut('cot',k,x); fut('cot',k+'_com',x.loc[:,com].reindex(columns=names))
# 3 overnight at futures costs
NS=['SPY','QQQ','IWM','GLD','SLV']; N1=pd.DataFrame({n:night(n) for n in NS})['1999-06':]; D1=pd.DataFrame({n:O('Close',n)/O('Open',n)-1 for n in NS}).reindex(N1.index); CL=pd.DataFrame({n:O('Close',n) for n in NS}); ma=CL.rolling(200).mean().reindex(N1.index); CL=CL.reindex(N1.index)
side=pd.Series(dict(SPY=.5,QQQ=.5,IWM=.6,GLD=.5,SLV=1.5))/1e4; NL=int(os.environ.get('NIGHTLAG','1'))
nv=N1.ewm(span=60,min_periods=60).std().shift(1)
filt=dict(all=CL*0+1.,down=(D1<0)*1.,up=(D1>0)*1.,above=(CL>ma)*1.,below=(CL<ma)*1.,downabove=((D1<0)&(CL>ma))*1.)
for g,nn in dict(idx=NS[:3],met=NS[3:],all5=NS).items():
    for k,f in filt.items():
        on=(N1[nn].notna()&nv[nn].notna()); w=(f[nn].shift(NL)/nv[nn]).where(on,0.); w=w.div(on.sum(axis=1).clip(lower=1),axis=0)*.10/252**.5; w=w.fillna(0)
        add('night',f'{g}_{k}',(w*N1[nn].fillna(0)).sum(axis=1)['2000':],(w.abs()*2*side[nn]).mul(early(N1.index),axis=0).sum(axis=1)['2000':])
# 4 auctions
j=pd.DataFrame(json.load(open(L/'auctions.json'))['data']); j=j[j.inflation_index_security!='Yes']; j['d']=pd.to_datetime(j.auction_date)
yb=(chg/e['px'].shift().abs())
for lab,pat,ser,c in [('30f',('30-Year','29-Year'),yb.US20[:'2024-03-28'],1.5e-4),('10f',('10-Year','9-Year'),yb.US10[:'2024-03-28'],1.5e-4),('30e',('30-Year','29-Year'),tr('TLT'),5e-4),('10e',('10-Year','9-Year'),tr('IEF'),5e-4)]:
    ser=ser.dropna(); loc=ser.index.get_indexer(sorted(set(j[j.original_security_term.str.startswith(pat)].d))); loc=loc[loc>=0]; b=np.zeros(len(ser)); a=b.copy()
    for k in loc: b[max(k-4,0):k+1]=1; a[k+1:k+6]=1       # days earned
    for nm,h in dict(before=-b,after=a,both=a-b).items(): h=pd.Series(h,ser.index); add('auction',lab+nm,h*ser,h.diff().abs().fillna(0)*c)
# 5 basis momentum: front minus next contract over a year;  6 calendar spreads
spr=pd.DataFrame({})
S={}
for n in names:
    d=pd.read_parquet(L/'mult'/f'{n}.pq'); d.index=pd.DatetimeIndex(d.index).normalize(); d=d[(d.index.day_of_week<5)&d.PRICE.notna()]
    sm=(d.PRICE_CONTRACT==d.PRICE_CONTRACT.shift())&(d.FORWARD_CONTRACT==d.FORWARD_CONTRACT.shift()); S[n]=(d.PRICE.diff()-d.FORWARD.diff()).where(sm)
S=pd.DataFrame(S).reindex(idx); PX=pd.read_parquet(D/'my_px.parquet')[names].reindex(idx); bm=(S/PX.abs().shift()).rolling(252,min_periods=180).sum(); bz=bm/bm.rolling(1260,min_periods=250).std()
fut('bmom','bm',bz); fut('bmom','bmcom',bz.loc[:,com].reindex(columns=names)); fut('bmom','bmrel',bz-clsmean(bz))
ss=S.ewm(span=35,min_periods=40).std().ffill(limit=10); sz=(S/ss.shift()).clip(-10,10); sc_=(2*unit/1).values*(sig/lastsig)/ss
for nm,x in dict(tsm=np.sign(sz.rolling(252,min_periods=126).sum()),long=sz.notna()*1.,bm=np.sign(bz)).items():
    for u,mk in dict(com=com,bond=cls=='Bond').items():
        good=(sc_.rolling(250,min_periods=100).median()<.3)&S.notna().rolling(10,min_periods=1).max().astype(bool); h=x.where(good).loc[:,mk]; h=h.div(h.count(axis=1).clip(lower=1),axis=0).shift(2).fillna(0); cst=(h.diff().abs().fillna(0)*sc_[h.columns]).fillna(0)+2*h.abs()*sc_[h.columns].fillna(0)*roll[h.columns]
        add('spread',nm+u,(h*sz[h.columns]).sum(axis=1)[:'2024-03-28'],cst.mul(pre,axis=0).sum(axis=1)[:'2024-03-28'])
# family picker, then equal weight across families with positive past mean
pos=pd.read_parquet(D/'mypos_base_lag2.parquet').astype(float); g,n=pnl(pos); FAMS={'main':{'main':n}}; P2={'main':{'main':pnl(pos,2.)[1]}}; FAMS.update(FAM); P2.update(PAY2)
Z={};Z2={}
for f,vs in FAMS.items():
    y={k:v*vt(v) for k,v in vs.items()}; y2={k:P2[f][k]*vt(v) for k,v in vs.items()}; Y=pd.DataFrame(y).reindex(idx); Y2=pd.DataFrame(y2).reindex(idx); o=pd.Series(0.,idx); o2=o.copy()
    for yr in range(1993,2027):
        H_=Y[Y.index.year<yr]; H_=H_.loc[:,H_.notna().sum()>1000]
        if not H_.shape[1]: continue
        w=mv(H_.fillna(0)) if f!='main' else pd.Series({'main':1.}); q=idx.year==yr; o[q]=(Y.loc[q,w.index].fillna(0)*w).sum(axis=1); o2[q]=(Y2.loc[q,w.index].fillna(0)*w).sum(axis=1)
    k=vt(o); Z[f]=(o*k).fillna(0); Z2[f]=(o2*k).fillna(0)
Z=pd.DataFrame(Z); Z2=pd.DataFrame(Z2)
def mix(cols):
    o=pd.Series(0.,idx); o2=o.copy(); cnt={}
    for yr in range(1997,2027):
        H_=Z[Z.index.year<yr][cols]; c=[x for x in cols if (H_[x]!=0).sum()>250 and H_[x].mean()>0]; q=idx.year==yr; cnt[yr]=c
        if c: o[q]=Z.loc[q,c].mean(axis=1); o2[q]=Z2.loc[q,c].mean(axis=1)
    k=vt(o); return (o*k).fillna(0),(o2*k).fillna(0),cnt
def show(t,r): print(f'{t:26s}',stats(r),'16+',stats(r,'2016')['cagr'],stats(r,'2016')['sh'],'Apr24+',stats(r,'2024-04-01')['sh'])
for f in Z: show(f,Z[f])
o,o2,cnt=mix(list(Z)); show('MY MIX',o); show('MY MIX 2x costs',o2); print(cnt[2016],cnt[2026])
labm=pd.read_csv(H.parent/'macro/returns_macro_mix_vol10.csv',index_col=0,parse_dates=True).ret; show('LAB MIX',labm.reindex(idx).fillna(0)); print('corr',round(o['2000':].corr(labm.reindex(idx).fillna(0)['2000':]),2),'worst day',round(100*o['2000':].min(),1))
show('mix without night',mix([c for c in Z if c!='night'])[0]); show('mix without main',mix([c for c in Z if c!='main'])[0]); show('sleeves only 2x',mix([c for c in Z if c!='main'])[1])
print((100*((1+o['2000':]).groupby(idx[idx>='2000'].year).prod()-1)).round(1).to_dict())
o['2000':].rename_axis('date').rename('ret').to_csv(H/f"returns_macro_mix_vol10_review{os.environ.get('SUF','')}.csv"); Z.to_parquet(D/'myfam.parquet')
