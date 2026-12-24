"""Attempts to break the rebuilt rule: fills, legs, eras, pick size, exposure, placebo calendars, leveraged form."""
import sys
from rebuild import *
p,r,idx,cal,au=load(); rf=rf_daily(idx); S=signals(cal,au); n=len(idx); R=r.values; F=rf.values; m=idx.year>=2008; im=idx[m]
V=ver_ret(S[:n],R,F); P=pick(V,rf,idx); w=target(S,P,idx)
def sh(x,a,b):
    z=pd.Series(x,im); z=z[(z.index.year>=a)&(z.index.year<=b)]; e=z-rf.reindex(z.index); return f'{((1+z).prod()**(252/len(z))-1)*100:.1f}%/yr shx {e.mean()/e.std()*252**.5:.2f}'
def show(nm,x): s=stats(pd.Series(x,im),rf[m]); print(nm,{k:s[k] for k in ('cagr','sharpe','sharpe_x','dd','nobest')})
x,_=account(w[m],R[m],F[m]); lab=pd.read_csv('../calendar_money/returns_auction_clock.csv',index_col=0,parse_dates=True).ret
print('lab',stats(lab,rf.reindex(lab.index)))
print('eras',{f'{a}-{b}':sh(x,a,b) for a,b in ((2008,2010),(2011,2018),(2013,2026),(2019,2021),(2022,2026))})
for k in (1,5,20,60,216): y,_=account(target(S,pick(V,rf,idx,k),idx)[m],R[m],F[m]); show(f'best {k}',y)
g,_=account(w[m],R[m],F[m],cost=0); show('gross',g)
# fills: early = one close sooner, late = one close later, open = next open / previous open (adjusted opens)
for nm,q in (('one session late',np.r_[0,w[:-1]]),('one session early',np.r_[w[1:],0])): y,_=account(q[m],R[m],F[m]); show(nm,y)
adjo=p.Open*p['Adj Close']/p.Close; ro=(adjo.shift(-1)/adjo-1).fillna(0).values   # open d -> open d+1
y,_=account(w[m],ro[m],F[m]); show('open half day late',y)
y,_=account(np.r_[w[1:],0][m],ro[m],F[m]); show('open half day early',y)
# legs, gross mean bp a day by era, and exposure
e=pd.Series(R,idx)-rf; W=pd.Series(w,idx)
for nm,k in (('short',W<0),('long',W>0)):
    c=(W*e)[k&(idx.year>=2008)]; print(nm,'days',len(c),'bp/day',round(c.mean()*1e4,2),{f'{a}-{b}':round(c[(c.index.year>=a)&(c.index.year<=b)].mean()*1e4,1) for a,b in ((2008,2010),(2011,2018),(2019,2021),(2022,2026))})
ex=pd.Series(x,im)-rf[m]; X=np.c_[np.ones(len(im)),e[m].values]; b,res,_,_=np.linalg.lstsq(X,ex.values,rcond=None); s2=res[0]/(len(im)-2); se=np.sqrt(s2*np.linalg.inv(X.T@X)[0,0])
print('mean weight',round(w[m].mean(),2),'beta to TLT',round(b[1],2),'alpha/yr %',round(b[0]*25200,2),'t',round(b[0]/se,2))
mo=ex.groupby(im.to_period('M')).sum(); print('months',len(mo),'t',round(mo.mean()/mo.std()*len(mo)**.5,2)); 
top=mo.sort_values(ascending=False); print('share of excess from best 12 months',round(top[:12].sum()/mo.sum(),2))
rng=np.random.default_rng(7); bs=np.array([rng.choice(mo.values,len(mo)).mean()*1200 for _ in range(5000)]); print('excess/yr 5-95%',np.percentile(bs,[5,50,95]).round(1),'P(<=0)',(bs<=0).mean())
# TMF
t=px('TMF'); rt=t['Adj Close'].pct_change().reindex(idx).fillna(0).values; m2=idx.year>=2010
for bo in (.03,.06,.10):
    y,_=account(w[m2]/3,rt[m2],F[m2],bor=bo,band=.02); s=stats(pd.Series(y,idx[m2]),rf[m2]); print('TMF third, borrow',bo,{k:s[k] for k in ('cagr','sharpe','sharpe_x','dd')})
y,_=account(w[m2],R[m2],F[m2]); s=stats(pd.Series(y,idx[m2]),rf[m2]); print('TLT same years',{k:s[k] for k in ('cagr','sharpe','sharpe_x','dd')})
y,_=account(w[m2]*2/3,rt[m2],F[m2],bor=.03,band=.02); s=stats(pd.Series(y,idx[m2]),rf[m2]); print('TMF 2x',{k:s[k] for k in ('cagr','sharpe','sharpe_x','dd')})
