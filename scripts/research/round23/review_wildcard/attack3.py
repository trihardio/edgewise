import rebuild as b, pandas as pd, numpy as np, warnings; warnings.filterwarnings('ignore')
r,pk,V=b.book(1); t=r.sum(1); ks=dict(long='L',short='S',hol='H',mePre='A',mePost='B')
def fixed(V,pk):
    out={}
    for n,K in ks.items():
        X=V[K].fillna(0).values; w=np.zeros(X.shape)
        for y,o in pk[n].items():
            if o: w[np.ix_(b.yr==y,o)]=1/len(o)
        out[n]=(X*w).sum(1)
    return pd.DataFrame(out,index=b.days)
for m in (1.5,2):
    x=fixed(b.book(m)[2],pk); s=x.sum(1); b.stats(s,f'{m}x costs, picks of 1x'); b.stats(s,'  since 2017','2017-01-01'); 
    if m==2: print(b.years(s)); [b.stats(x[n],'  2x '+n) for n in x]
# the same days, two price sources, both readings of which side Dukascopy prints
D=b.book(1,src='duka')[2]; ok=b.rd('dtk_USDJPY')[['08:00','09:55','10:20']].notna().all(axis=1)&b.rd('tk_USDJPY')[['08:00','09:55','10:20']].notna().all(axis=1)
n3=['long','short','hol']; a=fixed(V,pk)[n3].sum(1).where(ok,0); d=fixed(D,pk)[n3].sum(1).where(ok,0)
b.stats(a,'Tokyo legs LSE/Hist, same days','2015-01-01'); b.stats(d,'Tokyo legs Dukascopy, same days','2015-01-01'); Dm=b.book(1,src='duka',mode='mid')[2]; b.stats(fixed(Dm,pk)[n3].sum(1).where(ok,0),'  spread read as half each side','2015-01-01')
# selection rules
for k1,k2,k3,lk in ((90,15,15,8),(1,1,1,8),(5,3,3,8),(20,3,5,8),(9,3,5,5),(9,3,5,12),(9,3,5,0)):
    s=sum(b.top(V[K],k,2009,2026,l)[0] for K,k,l in (('L',k1,lk),('S',k1,lk),('H',k2,lk),('A',k3,0),('B',min(k3,9),0))); b.stats(s,f'top {k1}/{k2}/{k3} lookback {lk}')
b.stats(t-r.hol,'without the holiday leg'); b.stats(t-r.hol-r.mePre-r.mePost,'pay days only')
bad=pd.to_datetime(['2010-09-15','2011-03-18','2011-08-04','2011-10-31']); print('intervention days bp',(t.reindex(bad)*1e4).round(0).tolist()); x=t.copy(); x[bad]=0; b.stats(x,'without 4 intervention days')
z=t['2009':'2026-12-11']; z=z[z!=0]*1e4; print('avg bp %.2f t %.1f green %.0f%% worst %.0f %s'%(z.mean(),z.mean()/z.std()*len(z)**.5,(z>0).mean()*100,z.min(),z.idxmin().date()),'top 10 days share %.0f%%'%(z.nlargest(10).sum()/z.sum()*100))
# placebo: same procedure, pay days replaced by random other bank days
rng=np.random.default_rng(23); tag0=b.tag.copy(); other=np.nonzero(b.bank.values&tag0.isna().values)[0]; out=[]
for _ in range(20):
    f=pd.Series(np.nan,index=b.days); c=rng.choice(other,tag0.notna().sum(),False); f.iloc[c]=rng.choice(tag0.dropna().values,len(c)); b.tag=f
    p=b.rd('tk_USDJPY'); sp=b.spread_tab(b.rd('dtk_USDJPY'),b.rd('stk_USDJPY'),tag0.notna()); L,S,_=b.legs(p,sp,sp); s=b.top(L,9,2009,2026)[0]+b.top(S,9,2009,2026)[0]; out.append(b.stats(s,pr=False)[1])
b.tag=tag0; print('random days, pay legs: Sharpe mean %.2f best %.2f (real %.2f)'%(np.mean(out),max(out),b.stats(r.long+r.short,pr=False)[1]))
