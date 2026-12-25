"""Asia Clock: two trades made by forced or habitual buyers at known minutes. Everything is chosen each January from earlier years only.
Yen leg: pay days only, long dollar/yen into the 09:55 Tokyo fix, short after it (fx6.py: top tenth of 252 versions by past Sharpe, last 8 years).
Gold leg: every weekday, on the Shanghai clock; open days and Chinese holidays are two separate groups; window and direction by past t after costs, top 3 of 21 windows a group, only when the past mean beats the cost."""
from aulib import *; from jpcal import *
import fx6, sys
stat,yearly=fx6.stat,fx6.yearly
T=['08:00','09:00','09:30','10:00','10:30','11:00','11:30','13:30','15:00']
def gold(mult=1.,y0=2012,top=3,look=8,usd=.15,m='XAU',ret_rules=False,rng=None):
    """usd: dollars an ounce for one side (half of a 1.5-tick spread, commission of a 100-ounce future, slippage)."""
    D=pd.bdate_range('2009-03-20','2026-12-22'); D=D[~D.strftime('%m-%d').isin(['12-25','01-01'])]; op=D.isin(sse()); yr=D.year.values
    if rng is not None: op=op[rng.permutation(len(op))]
    global _X
    try: X=_X[m]
    except (NameError,KeyError):
        C=Clock(metal(m)); X=pd.concat({t:C.at('Asia/Shanghai',D,t)[m+'USD'] for t in T},axis=1); globals().setdefault('_X',{})[m]=X
    W=[(a,b) for i,a in enumerate(T) for b in T[i+1:] if int(b[:2])-int(a[:2])<=3]; R=np.column_stack([np.exp(X[b]-X[a])-1 for a,b in W]); c=2*usd/np.exp(X['09:00'].ffill()).values
    out=pd.Series(0.,D); rules={}
    for y in range(y0,2027):
        for nm,g in (('open',op),('shut',~op)):
            p=g&(yr<y)&(yr>=y-look); r=R[p]; n=np.isfinite(r).sum(0); mu=np.nanmean(r,0); sd=np.nanstd(r,0); cc=np.nanmean(c[(yr==y-1)]); t=(np.abs(mu)-cc)/sd*np.sqrt(n); k=[j for j in np.argsort(-t)[:top] if t[j]>0]; rules[y,nm]=[(W[j],int(np.sign(mu[j])),round(t[j],1)) for j in k]
            now=g&(yr==y)
            if k: out[now]=sum((np.nan_to_num(R[now][:,j]*np.sign(mu[j])-c[now]*mult*np.isfinite(R[now][:,j])) for j in k))/len(k)
    out=out[out.index.year>=y0]; return (out,rules) if ret_rules else out
def yen(mult=1.,y0=2012):
    V,VV=fx6.versions(),fx6.versions(mult); o=[]
    for y in range(y0,2027):
        z=0
        for side in ('up','dn'):
            past=V[side].loc[f'{y-8}':f'{y-1}']; s=(past.mean()/past.std()).sort_values(); pick=[p for p in s.index[-max(1,len(s)//10):] if past[p].mean()>0]
            if pick: z=z+VV[side].loc[f'{y}'][pick].mean(axis=1)
        o.append(z)
    return pd.concat(o)
def both(g,j): 
    ix=g.index.union(j.index); return g.reindex(ix).fillna(0)+j.reindex(ix).fillna(0)
if __name__=='__main__':
    res={}
    for mult in (1,2):
        g,rules=gold(mult,ret_rules=True); j=yen(mult); res[mult]=(g,j); print(stat(g,f'gold {mult}x cost')); print(stat(j,f'yen {mult}x cost')); print(stat(both(g,j),f'both {mult}x cost'))
    g,j=res[1]; print('gold',yearly(g)); print('yen ',yearly(j)); print('both',yearly(both(g,j))); print('both 2x',yearly(both(*res[2])))
    for y in (2012,2016,2020,2026): print(y,rules[y,'open'],'|',rules[y,'shut'])
    print('correlation gold with yen leg %.2f'%pd.concat([g,j],axis=1).fillna(0).corr().iloc[0,1])
    for top in (1,3,6,12): print(stat(gold(1,top=top),f'gold top {top}'),'| 2x',stat(gold(2,top=top))[36:58])
    for u in (.10,.25): print(stat(gold(1,usd=u),f'gold, ${u} an ounce a side'))
    rng=np.random.default_rng(2); s=[(lambda y:y.mean()/y.std()*252**.5)(gold(1,rng=rng)) for _ in range(40)]; print('open/shut labels shuffled: Sharpe mean %.2f, 95%% %.2f, max %.2f, real %.2f'%(np.mean(s),np.quantile(s,.95),max(s),g.mean()/g.std()*252**.5))
    b=both(g,j); b.index.name='date'; b.rename('ret').to_csv(H/'returns_asia_clock.csv'); g.rename('ret').rename_axis('date').to_csv(H/'data/ret_gold.csv'); j.rename('ret').rename_axis('date').to_csv(H/'data/ret_yen.csv')
