"""Own night trees ranked on a 15:49 price, five draws of the measured 0.091 ATR noise, rolling chain; the draw nearest the mean return is saved."""
import numpy as np,pandas as pd,night as N,fit as F
from day import sr,stat
D=N.D; x=N.mine(); x=x[N.true_price(x)>=5]; cal=np.sort(pd.read_parquet(D/'p.parquet',columns=['d']).d.unique()); nx=dict(zip(cal[:-1],cal[1:])); O=[]
for yr in range(2013,2027):
    z=np.load(D/f'night_{yr}.npz',allow_pickle=True); v=F.load('night',yr,yr); v=v[v.adv>=5e7].reset_index(drop=True); o=v[['sym']].copy(); o['d']=v.d.map(nx)
    for i in range(5):
        r=np.random.default_rng(100*i+yr); c=v.c.values*(1+r.normal(size=len(v))*.091*v.atr.values); t=v.copy(); hi,lo=np.maximum(v.h,c),np.minimum(v.l,c); A=v.atr*v.pc
        t['rng0'],t['clv0'],t['ret0'],t['day0'],t['low0'],t['rv0']=(hi-lo)/A,(c-lo)/(hi-lo).replace(0,np.nan),(c/v.pc-1)/v.atr,(c/v.o-1)/v.atr,lo/v.pc-1,v.rv0*np.exp(r.normal(size=len(v))*.1)
        for a,b in (('r5n','r5'),('r20n','r20'),('hhn','hh')): t[a]=(1+v[b])*c/v.pc-1
        o[f's{i}']=F.gb_pred(F.codes(F.night_x(t),list(z['E'])),(z['f'],z['b'],z['v']))
    O.append(o)
x=x.merge(pd.concat(O),on=['sym','d']); Z={}
for i in range(5): x['s']=x[f's{i}']; Z[i]=N.run(x,f'own trees at 15:49, draw {i}')
Z=pd.DataFrame(Z); m=Z.apply(lambda z:(1+z).prod()**(252/len(z))).pipe(lambda c:(c-c.mean()).abs().idxmin()); Z[m].rename_axis('date').rename('ret').to_csv(D/'night_own_1549.csv'); print('saved draw',m); print(stat(Z.mean(axis=1),'average of the five draws'))
