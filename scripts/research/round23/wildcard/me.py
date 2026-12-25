"""Month End Fix: on the last two business days of the month, against the month's S&P move, before the 16:00 London fix; turned round after it. Four pairs with minutes to December 2026."""
from fxlib import *; import gc
from fx6 import stat,yearly
PS=['eurusd','gbpusd','audusd','usdjpy']; SG=dict(eurusd=-1,gbpusd=-1,audusd=-1,usdjpy=1); T=['10:00','12:00','13:15','14:00','15:00','15:30','15:59','16:30','17:00','18:00']
def spreads():
    o={}
    for p in PS:
        L=[]
        for f in sorted((H/('data/lop' if p=='usdjpy' else f'data/lop_{p}')).glob('*.parquet')):
            if p=='usdjpy' and f.stem[-2:] not in ('03','06','08','12'): continue
            d=pd.read_parquet(f); d=d if 'minute' in d.columns else d.reset_index(); i=pd.DatetimeIndex(d.minute); i=(i.tz_localize(None) if i.tz is not None else i).tz_localize('America/New_York',ambiguous='NaT',nonexistent='NaT').tz_convert('Europe/London'); k=i.strftime('%H:%M').isin(T); L.append(pd.DataFrame(dict(y=i.year[k],hm=i.strftime('%H:%M')[k],s=(1e4*d.spread_avg/d.close).values[k])))
        t=pd.concat(L).dropna().groupby(['y','hm']).s.mean().unstack(); b=t.loc[2015:2016].mean(); o[p]=pd.DataFrame({y:(t.loc[min(y,int(t.index.max()))] if y>=2015 else b*(3 if y<2009 else 1.5)) for y in range(2001,2027)}).T
    return o
def prices():
    f=H/'data/me_px.parquet'
    if f.exists(): return pd.read_parquet(f)
    D=pd.bdate_range('2001-02-01','2026-12-10'); D=D[~D.strftime('%m-%d').isin(['12-25','01-01','12-26'])]; o={}
    for p in PS:
        c=p.upper()+'_o'; l=panel()[[c]].dropna(); h=pd.concat([hist(p)[[c]][:'2017-01-01 23:00'],l['2017-01-01 23:01':]]).sort_index(); s=h[c]; s=s[(np.log(s/s.rolling(11,center=True,min_periods=1).median())).abs()<.015]; C=Clock(s.to_frame())
        for t in T: o[f'{p} {t}']=C.at('Europe/London',D,t)[p.upper()]
        del C,h,l; gc.collect()
    o=pd.DataFrame(o); o.to_parquet(f); return o
def month_move():
    x=(1+pd.read_parquet(H.parents[1]/'round21/index_options/data/panel.parquet',columns=['spx']).spx.fillna(0)).cumprod(); return x
def setup():
    P=prices(); D=P.index; x=month_move(); s=x.reindex(D.union(x.index)).ffill().reindex(D).shift(1); mm=x.resample('ME').last(); base=np.array([mm.asof(pd.Timestamp(d.year,d.month,1)-pd.Timedelta(days=1)) for d in D]); mtd=np.log(s/base)
    M=pd.PeriodIndex(D,freq='M'); n=pd.Series(1,D).groupby(M); pos=n.cumsum()-n.transform('sum')-1; full=pd.Series(M<pd.Period('2026-12'),D); return P,D,mtd,pos.where(full,0)
SIZ=dict(sign=lambda m:np.sign(m),line=lambda m:(m/.04).clip(-1,1),over2=lambda m:np.sign(m)*(m.abs()>.02))
PRE=['10:00','12:00','13:15','14:00','15:00']; POST=['16:30','17:00','18:00']
def versions(mult=1.,shift=None,perm=None):
    P,D,mtd,pos=setup(); 
    if perm is not None: mtd=pd.Series(perm.permutation(mtd.values),D)
    S=spreads.cache; o={}
    day={'last':pos==-1,'prev':pos==-2} if shift is None else {'last':pos==-1-shift,'prev':pos==-2-shift}
    yr=D.year
    for dn,k in day.items():
        for sn,sf in SIZ.items():
            w=sf(mtd).where(k,0.).fillna(0.)
            for leg,L in (('pre',[(a,'15:59',-1) for a in PRE]),('post',[('15:59',b,1) for b in POST])):
                for a,b,sg in L:
                    r=0
                    for p in PS:
                        m=SG[p]*(P[f'{p} {b}']-P[f'{p} {a}']); q=w*sg; long=np.sign(q)*SG[p]>0; sp=np.where(long,S[p][a].reindex(yr).values,S[p][b].reindex(yr).values); r=r+((q*m).fillna(0)-q.abs()*(sp+.6)*mult/1e4)/len(PS)
                    o[(leg,dn,sn,a if leg=='pre' else b)]=r
    return pd.DataFrame(o)
def chain(V,VV,y0=2009,share=.34):
    o=[]
    for y in range(y0,2027):
        z=0
        for leg in ('pre','post'):
            for dn in ('last','prev'):
                q=V[leg][dn].loc[:f'{y-1}']; s=(q.mean()/q.std()).sort_values(); k=[c for c in s.index[-max(1,int(len(s)*share)):] if q[c].mean()>0]
                if k: z=z+VV[leg][dn].loc[f'{y}'][k].mean(axis=1)
        o.append(z if not np.isscalar(z) else VV.loc[f'{y}'].iloc[:,0]*0)
    return pd.concat(o)
if __name__=='__main__':
    spreads.cache=spreads(); print('full spread bp 2016, 2020, 2026 at 14:00, 15:59, 17:00:',{p:[[round(float(t.loc[y,h]),2) for h in ('14:00','15:59','17:00')] for y in (2016,2020,2026)] for p,t in spreads.cache.items()})
    V,V2=versions(),versions(2.); a=V.loc['2009':]; print('versions',V.shape[1],'above zero 2009-26: %.2f, at 2x %.2f'%((a.mean()>0).mean(),(V2.loc['2009':].mean()>0).mean()))
    for leg in ('pre','post'):
        for dn in ('last','prev'): v=a[leg][dn].mean(axis=1); w=v[v!=0]; print(leg,dn,stat(v,'all versions'),'t %.1f'%(w.mean()/w.std()*len(w)**.5),'2x',stat(V2.loc['2009':][leg][dn].mean(axis=1))[35:58])
    for nm,VV in (('1x',V),('2x',V2)):
        A=sum(VV.loc['2009':][l][d].mean(axis=1) for l in ('pre','post') for d in ('last','prev')); c=chain(V,VV); print(stat(A,nm+' all versions, 4 legs')); print(stat(c,nm+' yearly pick')); print('  ',yearly(c)); 
        if nm=='1x': main=c
    print('since 2017',stat(main['2017':])[35:])
    print('same rule two, five, ten days earlier: Sharpe',[round((lambda c:c.mean()/c.std()*252**.5)(chain(*(lambda v:(v,v))(versions(shift=k)))),2) for k in (2,5,10)])
    rng=np.random.default_rng(4); s=[(lambda c:c.mean()/c.std()*252**.5 if c.std()>0 else 0)(chain(*(lambda v:(v,v))(versions(perm=rng)))) for _ in range(20)]; print('month moves shuffled, 20 draws: mean %.2f best %.2f, real %.2f'%(np.mean(s),max(s),main.mean()/main.std()*252**.5))
    main.rename('ret').rename_axis('date').to_csv(H/'data/ret_me.csv'); chain(V,V2).rename('ret').rename_axis('date').to_csv(H/'data/ret_me2.csv')
