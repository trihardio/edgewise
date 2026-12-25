import rebuild as b, pandas as pd, numpy as np, sys, warnings; warnings.filterwarnings('ignore')
W='scripts/research/round23/wildcard/'; sys.path.insert(0,W)
lab=pd.read_csv(W+'returns_fix_clock.csv',index_col=0,parse_dates=True).ret
import yen1; print('lab final code: pay-day versions',yen1.allv(1.).shape[1],'example',list(yen1.allv(1.).columns)[:2])
full=dict(b.SETS)
def run(nm,k,save=False):
    r,pk,V=b.book(1); r['long'],pk['long']=b.top(V['L'],k,2009,2026); r['short'],pk['short']=b.top(V['S'],k,2009,2026); t=r.sum(1)
    print('=====',nm); b.stats(t,'1x'); print(b.years(t)); b.stats(t,' since 2017','2017-01-01'); j=pd.concat([t,lab],axis=1).dropna()['2009':]; print(' corr with lab %.3f'%j.corr().iloc[0,1])
    b.stats(r.long+r.short,' pay legs'); b.stats(r.hol,' holiday leg'); b.stats(r.mePre+r.mePost,' month end')
    for m in (1.5,2):
        VV=b.book(m)[2]; s=0
        for n,K in dict(long='L',short='S',hol='H',mePre='A',mePost='B').items():
            X=VV[K].fillna(0).values; w=np.zeros(X.shape)
            for y,o in pk[n].items():
                if o: w[np.ix_(b.yr==y,o)]=1/len(o)
            s=s+(X*w).sum(1)
        s=pd.Series(s,index=b.days); b.stats(s,f' {m}x costs'); 
        if m==2: b.stats(s,'  since 2017','2017-01-01'); print(b.years(s))
    z=t['2009':'2026-12-11']; z=z[z!=0]*1e4; print(' n %d avg bp %.2f t %.1f green %.0f%% worst %.0f %s'%(len(z),z.mean(),z.mean()/z.std()*len(z)**.5,(z>0).mean()*100,z.min(),z.idxmin().date()))
    print(' 2026 picks',[list(V['L'].columns)[i][1:] for i in pk['long'][2026]][:3],[list(V['S'].columns)[i][1:] for i in pk['short'][2026]][:3])
    if save: t['2009':'2026-12-11'].rename('ret').rename_axis('date').to_csv(b.R+'../returns_fix_clock_rebuild.csv',float_format='%.8f'); t.rename('ret').to_csv(b.R+'r_all.csv')
    return V,pk
run('as described: three day sets, top 9 of 90',9,True)
b.SETS.clear(); b.SETS['all']=full['all']; V,pk=run('as coded: all six pay days only, top 3 of 30',3)
r=b.book(1,shift=1)[2]; q=0
for n,K in (('long','L'),('short','S')):
    for A,s in ((V,1),(r,2)):
        X=A[K].fillna(0).values; w=np.zeros(X.shape)
        for y,o in pk[n].items():
            if o: w[np.ix_(b.yr==y,o)]=1/len(o)
        b.stats(pd.Series((X*w).sum(1),index=b.days),f'  as coded {n} leg, minute late={s-1}')
