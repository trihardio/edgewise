"""Pay Day Yen, final chain, bid-bar costs: legs up (into the fix), dn (after it), hol (short dollar on weekdays when Tokyo banks are shut). Rule: each January the top tenth of versions by Sharpe of the last 8 years, only if its past mean after costs is above zero."""
import sys; from fxlib import *; from jpcal import *
import fx6
from fx6 import stat,yearly,SP
from yen1 import allv,pick
J=fx6.J; Bd=pd.bdate_range('2001-01-04','2026-12-10'); Bd=Bd[~Bd.strftime('%m-%d').isin(['12-25','01-01'])]; N=Bd[~Bd.isin(J)]
C=Clock(pd.read_parquet(H/'data/uj.parquet')); TI=['08:30','09:00','09:30']; TO=['09:55','10:30','11:00','12:00','15:00']; hp={t:C.at('Asia/Tokyo',N,t).USDJPY for t in TI+TO}
for t in TO: SP[t]=SP[t] if t in SP else SP['12:00']
def hol(mult=1.):
    return pd.DataFrame({(a,b):(1-np.exp(hp[b]-hp[a])-(SP[b].reindex(N.year).values*1.5+.6)*mult/1e4).fillna(0) for a in TI for b in TO})   # spread on a holiday: half as wide again
def hpick(V,VV,y0=2009):
    o=[]
    for y in range(y0,2027):
        p=V.loc[f'{y-8}':f'{y-1}']; s=(p.mean()/p.std()).sort_values(); k=[c for c in s.index[-3:] if p[c].mean()>0]; z=VV.loc[f'{y}']; o.append(z[k].mean(axis=1) if k else z.iloc[:,0]*0)
    return pd.concat(o)
def join(a,b): i=a.index.union(b.index); return a.reindex(i).fillna(0)+b.reindex(i).fillna(0)
if __name__=='__main__':
    V={m:allv(m) for m in (1.,1.5,2.)}; Hh={m:hol(m) for m in V}; out={}
    print('holiday versions above zero %.2f, at 2x %.2f'%((Hh[1.].loc['2009':].mean()>0).mean(),(Hh[2.].loc['2009':].mean()>0).mean()))
    for m in V:
        y,R=pick(V[1.],V[m],outs='10:30'); h=hpick(Hh[1.],Hh[m]); out[m]=(y,h); print(stat(y,f'pay days {m}x')); print(stat(h,f'Tokyo shut {m}x')); print(stat(join(y,h),f'all {m}x')); print('   ',yearly(join(y,h)))
    z=join(*out[1.]); r=z[z!=0]*1e4; print('trades',len(r),'t %.1f'%(r.mean()/r.std()*len(r)**.5),'gross win/loss %.2f / %.2f bp'%(r[r>0].mean(),r[r<0].mean())); by=z.groupby(z.index.year).sum(); k=by.idxmax(); print('without best year',k,stat(z[z.index.year!=k])[35:59])
    wk=z.resample('W').sum(); mo=z.resample('ME').sum(); print('green: days %.0f%% weeks %.0f%% months %.0f%%, worst day %.2f%% on %s'%(100*(r>0).mean(),100*(wk[wk!=0]>0).mean(),100*(mo>0).mean(),100*z.min(),z.idxmin().date()))
    print('2017 on',stat(z['2017':])[35:]); print('2017 on, 2x',stat(join(*out[2.])['2017':])[35:]); print('rules for 2026',R[2026,'up'],R[2026,'dn'])
    # luck: same procedure on random bank days instead of pay days
    rng=np.random.default_rng(3); pay0=fx6.go.values>0; s=[]; import yen1
    for _ in range(25):
        f=np.zeros(len(J),bool); o=np.nonzero(~pay0)[0]; f[rng.choice(o,pay0.sum(),False)]=True; yen1.pay=f; q=allv(1.); x,_=pick(q,q,outs='10:30'); s.append(x.mean()/x.std()*(len(x)/17.93)**.5)
    print('same procedure on random other days, 25 draws: Sharpe mean %.2f, best %.2f'%(np.mean(s),max(s)))
    for L in (3,5,8):
        g=z*L; e=(1+g).cumprod(); b=np.array([rng.choice(g[g!=0].values,85*3) for _ in range(4000)]); print(f'{L}x: {100*(e.iloc[-1]**(1/17.93)-1):.1f}% a year over cash, vol {100*g.std()*(len(g)/17.93)**.5:.1f}%, worst fall {100*(1-e/e.cummax()).max():.1f}%, chance of losing half in 3 years {100*((1+b).cumprod(1).min(1)<.5).mean():.1f}%')
    z.rename('ret').rename_axis('date').to_csv(H/'data/ret_pay_day_yen.csv')
