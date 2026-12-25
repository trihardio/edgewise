"""Pay Day Yen: long dollar/yen into the 09:55 Tokyo fix on pay days, short after it. All versions, real spreads, costs by side, rolling choice each January."""
from fxlib import *; from jpcal import *
P=pd.read_parquet(H/'data/path.parquet'); J=P.index; go=gotobi(J); yr=J.year.values
S=pd.read_parquet(H/'data/spread.parquet'); S=S[S.day.isin(J)]
def cost_table():
    """bp a side: half the quoted spread of that minute (median of the year, pay days) + 0.2 commission + 0.1 slippage. Before 2015 no quotes: 3 times (to 2008) and 1.5 times (to 2014) the spread of 2015-16."""
    q=S[S.hm.isin(P.columns)&S.day.isin(J[go>0])]; t=q.groupby([q.day.dt.year,'hm']).sp.mean().unstack().reindex(columns=P.columns).ffill(axis=1).bfill(axis=1)
    b=t.loc[2015:2016].mean(); o={y:(t.loc[min(y,2026)] if y>=2015 else b*(3 if y<2009 else 1.5)) for y in range(2001,2027)}
    return pd.DataFrame(o).T/2+.3
K=cost_table()
SP=(K-.3)*2  # full spread by year and minute
def legcost(side,a,b):
    """bp for one round trip on bid bars: a long buys at the ask when it opens, a short buys at the ask when it closes; plus 0.2 commission and 0.1 slippage a side."""
    return SP[a if side=='up' else b].reindex(yr).values+.6
UP_IN=['08:00','08:30','09:00','09:15','09:30']; X=['09:52','09:53','09:54','09:55','09:56','09:57']; DN_OUT=['10:05','10:10','10:15','10:20','10:30','10:45','11:00','11:30','12:00']
SETS=dict(all6=(5,10,15,20,25,31),mid=(10,15,20,25),no5=(10,15,20,25,31))
def leg(a,b,sign,days,mult=1.):
    m=go.isin(days).values; r=sign*(np.exp(P[b]-P[a])-1); c=legcost('up' if sign>0 else 'dn',a,b)/1e4*mult
    return (r-c).where(m,0.).fillna(0.)
def versions(mult=1.):
    o={}
    for n,d in SETS.items():
        for a in UP_IN:
            for x in X: o[('up',n,a,x)]=leg(a,x,1,d,mult)
        for x in X:
            for b in DN_OUT: o[('dn',n,x,b)]=leg(x,b,-1,d,mult)
    return pd.DataFrame(o)
def stat(y,lab=''):
    e=(1+y).cumprod(); n=(y.index[-1]-y.index[0]).days/365.25; w=y[y!=0]; dd=(1-e/e.cummax()).max()
    return f"{lab:34s} {100*(e.iloc[-1]**(1/n)-1):5.2f}%/y sharpe {y.mean()/y.std()*np.sqrt(len(y)/n):5.2f} dd {100*dd:4.2f}% trades/y {len(w)/n:4.0f} win {100*(w>0).mean():3.0f}% avg {1e4*w.mean():+.2f}bp worst {100*y.min():.2f}%"
def yearly(y): return ' '.join(f'{k%100:02d}:{100*g.sum():+.1f}' for k,g in y.groupby(y.index.year))
if __name__=='__main__':
    print('cost a side bp',{y:K.loc[y,['08:00','09:55','10:15','11:00']].round(2).tolist() for y in (2005,2012,2016,2020,2023,2026)})
    V=versions(); V2=versions(2.); print('versions',V.shape[1])
    for side in ('up','dn'):
        v=V[side]; a=v.loc['2009':]; t=a.mean()/a.std(); print(side,'share of versions above zero 2009-26 %.2f, at 2x %.2f'%((a.mean()>0).mean(),(V2[side].loc['2009':].mean()>0).mean()),'best',t.sort_values().index[-1],'worst',t.sort_values().index[0])
    y0=2009; R={}
    for nm,VV in (('1x',V),('2x',V2)):
        both=VV.loc[f'{y0}':]; R[nm,'all up']=both['up'].mean(axis=1); R[nm,'all down']=both['dn'].mean(axis=1); R[nm,'all versions, both legs']=both['up'].mean(axis=1)+both['dn'].mean(axis=1)
        for side in ('up','dn'):
            o=[]
            for y in range(y0,2027):
                past=V[side].loc[:f'{y-1}']; past=past[past.index.year>=y-8]; s=(past.mean()/past.std()).sort_values(); pick=s.index[-max(1,len(s)//10):]; pick=[p for p in pick if past[p].mean()>0]; z=VV[side].loc[f'{y}']; o.append(z[pick].mean(axis=1) if pick else z.iloc[:,0]*0)
            R[nm,'pick '+side]=pd.concat(o)
        R[nm,'pick both']=R[nm,'pick up']+R[nm,'pick dn']
    for k,y in R.items(): print(stat(y,' '.join(k))); 
    for k in (('1x','all versions, both legs'),('2x','all versions, both legs'),('1x','pick both'),('1x','all down'),('1x','all up')): print(k,yearly(R[k]))
    pd.DataFrame({' '.join(k):v for k,v in R.items()}).to_parquet(H/'data/book.parquet')
    # luck: same number of other bank days drawn at random, same versions' average
    rng=np.random.default_rng(1); m0=np.nonzero((yr>=y0)&(go.values==0))[0]; d=P.iloc[m0]; c=K.loc[d.index.year]
    up=np.mean([(d[x].values-d[a].values)-(c[a].values+c[x].values)/1e4 for a in UP_IN for x in X],axis=0); dn=np.mean([-(d[b].values-d[x].values)-(c[b].values+c[x].values)/1e4 for x in X for b in DN_OUT],axis=0)
    z=np.nan_to_num(up+dn); n=int(((yr>=y0)&(go.values>0)).sum()); s=[rng.choice(z,n,False).mean()*1e4 for _ in range(2000)]; real=R['1x','all versions, both legs']; real=real[real!=0].mean()*1e4
    print('random other days: mean %.2f bp, 95%% %.2f, 99.9%% %.2f; pay days %.2f'%(np.mean(s),np.quantile(s,.95),np.quantile(s,.999),real))
