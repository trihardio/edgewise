"""Fix Clock: one account, at most 1x its money in currencies, three clocks: Tokyo 09:55 on pay days, Tokyo bank holidays, London 16:00 at the end of the month. Final numbers and returns file."""
import yen3, me, fx6; from yen3 import *
from me import chain
if __name__=='__main__':
    V1=allv(1.); H1=yen3.hol(1.); me.spreads.cache=me.spreads(); M1=me.versions(1.); out={}; legs={}
    for m in (1.,1.5,2.):
        y,R=pick(V1,allv(m),outs='10:30'); h=hpick(H1,yen3.hol(m)); e=chain(M1,me.versions(m)); out[m]=join(join(y,h),e); legs[m]=(y,h,e)
    z=out[1.]; Yr=17.93
    for m in out: print(stat(out[m],f'Fix Clock {m}x costs')); print('  ',yearly(out[m]))
    for n,l in zip(('pay days','Tokyo shut','month end'),legs[1.]): print(stat(l,n))
    r=z[z!=0]*1e4; print('trade days',len(r),'avg %.2f bp t %.1f'%(r.mean(),r.mean()/r.std()*len(r)**.5)); by=z.groupby(z.index.year).sum(); print('without best year',by.idxmax(),stat(z[z.index.year!=by.idxmax()])[35:59]); print('since 2017',stat(z['2017':])[35:],'| 2x',stat(out[2.]['2017':])[35:59])
    d=z.reindex(pd.bdate_range(z.index[0],z.index[-1])).fillna(0); wk=z.resample('W').sum(); mo=z.resample('ME').sum(); print('green: traded days %.0f%% weeks %.0f%% months %.0f%% worst day %.2f%% %s, worst since 2017 %.2f%%'%(100*(r>0).mean(),100*(wk[wk!=0]>0).mean(),100*(mo>0).mean(),100*z.min(),z.idxmin().date(),100*z['2017':].min())); print('three ordinary-year sd: one year sd %.2f%%'%(100*d['2017':].std()*260**.5))
    rng=np.random.default_rng(1)
    for L in (1,3,5,8):
        g=z*L; e=(1+g).cumprod(); b=np.array([rng.choice(g[g!=0].values,300) for _ in range(4000)]); print(f'{L}x: {100*(e.iloc[-1]**(1/Yr)-1):.1f}% a year over cash, worst fall {100*(1-e/e.cummax()).max():.1f}%, half lost within 3 years {100*((1+b).cumprod(1).min(1)<.5).mean():.1f}%; at 2x costs {100*(((1+out[2.]*L).prod())**(1/Yr)-1):.1f}%')
    print('correlation of the three legs',pd.concat(legs[1.],axis=1).fillna(0).corr().round(2).values.tolist())
    z.rename('ret').rename_axis('date').to_csv(H/'returns_fix_clock.csv',float_format='%.8f'); out[2.].rename('ret').rename_axis('date').to_csv(H/'data/ret_fix2.csv')
