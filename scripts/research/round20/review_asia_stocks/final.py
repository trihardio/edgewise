"""corrected chain: my rebuild + real sales of dead names + late filers out from 2026. Daily marks, compared with the lab's file."""
from core import *; from dead import fm; import os, warnings; warnings.simplefilter('ignore')
INS='2881 2882 2891 2885 2886 2887 2892 2880 2883 5880 2832 2850 2851 2852 2816 2867 2905 2207'.split(); YD='../asia_stocks/data/tw/yahoo/'
def ds(s): e=(1+s).cumprod(); return f"cagr {(e.iloc[-1]**(365.25/(s.index[-1]-s.index[0]).days)-1)*100:.1f} sharpe {s.mean()/s.std()*len(s)**.5/((s.index[-1]-s.index[0]).days/365.25)**.5:.2f} fall {(1-e/e.cummax().clip(lower=1)).max()*100:.1f}"
dy=lambda s:' '.join(f'{y}:{(np.prod(1+g)-1)*100:.0f}' for y,g in s.groupby(s.index.year))
tr={2006:8944.43,2014:14172.40,2026:86319.12}; print('TAIEX with dividends (TWSE): 2007-2026 %.1f%%, 2015-2026 %.1f%% a year'%((tr[2026]/tr[2006])**(1/19.98)*100-100,(tr[2026]/tr[2014])**(1/11.98)*100-100))
cache={}
def yh(c):
    if c not in cache: f=YD+c+'.parquet'; x=pd.read_parquet(f) if os.path.exists(f) else pd.DataFrame(); cache[c]=x[~x.index.duplicated()] if len(x) else x
    return cache[c]
cal=yh('2330').index
for b,y0,c0,nm in(('sii',2004,2007,'main'),('otc',2012,2015,'tpex')):
    A=panel(b,extra_rev=fm()); G=facts(A); U,S=scores(A,G); r,gone,cb,cs,px=returns(A); T=A['T']; ent=pd.DatetimeIndex(A['ent']); yr=ent.year.values
    for v in S.values(): v[np.ix_(np.array(A['fms'])>='2026-02',np.isin(A['codes'],INS))]=np.nan
    for j,c in enumerate(A['codes']):   # the open month, marked to the last close
        x=yh(c) if np.isfinite(px[-1,j]) else ()
        if len(x) and ent[-1] in x.index: r[-1,j]=x.a.iloc[-1]/(x.o[ent[-1]]*x.a[ent[-1]]/x.c[ent[-1]])-1
    R={v:book(A,S[v[0]],(r,gone,cb,cs,px),v[1],v[2],detail=True,last=True) for v in VERS}; rets={v:np.r_[z[0][:-1],np.nan] for v,z in R.items()}; c,ch=chain(rets,A,y0,c0); print(nm,'monthly',{k:round(float(v),2) for k,v in stat(c).items()},years(c,A)); print('  picks',{y:'_'.join(map(str,v)) for y,v in ch.items()}); out=[]; nop=n=0
    c2,_=chain({v:np.r_[book(A,S[v[0]],(r,gone,cb,cs,px),v[1],v[2],mult=2.)[0]] for v in VERS},A,y0,c0); print('  2x costs',{k:round(float(v),2) for k,v in stat(c2).items()}); ys={y:np.nanprod(1+c[yr==y]) for y in range(c0,2027)}; best=max(ys,key=ys.get); print('  without',best,{k:round(float(v),2) for k,v in stat(np.where(yr==best,np.nan,c)).items()})
    up=[]
    for t in range(T):
        if yr[t] not in ch or yr[t]<c0: continue
        v=ch[yr[t]]; ret,_,H=R[v]; h=[x for x in H if x[0]==t][0]; _,ii,w,g=h; up+=list(g>0); d=cal[(cal>=ent[t])&(cal<(ent[t+1] if t<T-1 else cal[-1]+pd.Timedelta(days=1)))]; nav=np.full(len(d),1-w.sum())
        for i,wi,gi in zip(ii,w,g):
            x=yh(A['codes'][i]); n+=1; p=np.ones(len(d))
            if len(x) and ent[t] in x.index and x.o[ent[t]]>0: p=(x.a.reindex(d).ffill()/(x.o[ent[t]]*x.a[ent[t]]/x.c[ent[t]])).fillna(1).values
            else: nop+=1
            nav+=wi*p*np.exp(np.log(max(1+gi,.01)/max(p[-1],.01))*np.linspace(1/len(d),1,len(d)))
        q=np.r_[nav[0]-1,nav[1:]/nav[:-1]-1]; q[0]=(1+q[0])*(1+ret[t])/nav[-1]-1; out.append(pd.Series(q,d))
    s=pd.concat(out); s.index.name='date'; s.rename('ret').to_csv(f'returns_tw_sales_{nm}_corrected.csv'); print('  DAILY',ds(s),dy(s),'position months',n,'no path',nop,'win rate %.0f%%'%(100*np.mean(up)),'Dec 14 on %.1f%%'%(((1+s['2026-12-14':]).prod()-1)*100))
    L=pd.read_csv(f'../asia_stocks/returns_tw_sales_{nm}.csv',index_col=0,parse_dates=True).ret; J=pd.concat([s,L],axis=1,keys=['a','b']).dropna(); print('  LAB  ',ds(L),dy(L),'corr daily %.2f'%J.corr().iloc[0,1]); L5=L['2015':]; print('  lab from 2015',ds(L5),'| ours from 2015',ds(s['2015':]))
