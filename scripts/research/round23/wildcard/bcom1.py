"""January reweighting of the Bloomberg commodity index: funds sell last year's winners and buy the losers on business days 6 to 10. Losers minus winners, equal risk, by window; other months as placebo."""
import sys; from pathlib import Path
R=Path(__file__).resolve().parents[2]; sys.path.insert(0,str(R/'round22/picks_commodities'))
import numpy as np, pandas as pd
from lib import *
m,px,r,k,s=panel(); I=[c for c in 'CRUDE_W HEATOIL GASOILINE GAS_US GOLD SILVER COPPER ALUMINIUM NICKEL ZINC CORN WHEAT REDWHEAT SOYBEAN SOYMEAL SOYOIL COFFEE COTTON2 SUGAR11 LIVECOW LEANHOG'.split() if c in r]
r=r[I]; v=vol(r); print(len(I),r.index[0].date(),r.index[-1].date()); ix=r.index
def ev(month,y0=1999):
    out=[]
    for y in range(y0,2028):
        a=ix.searchsorted(pd.Timestamp(y,month,1))   # first business day of the month
        if a<260 or a+20>=len(ix): continue
        past=np.log1p(r.iloc[a-252:a-1]).sum(min_count=200); vv=v.iloc[a-2]; f=(past).rank(); f=-(f-f.mean()); w=(f/vv).fillna(0); w=w/ (np.abs(f).sum()) *.1*2
        d=r.iloc[a-10:a+20].fillna(0)@w; out.append(pd.Series(d.values,index=range(-9,21),name=y))
    return pd.DataFrame(out)
W=dict(before=(-9,0),d1_5=(1,5),d6_10=(6,10),d1_10=(1,10),d11_20=(11,20))
for mo in (1,):
    e=ev(mo); print(e.shape)
    for n,(a,b) in W.items():
        x=e.loc[:,a:b].sum(axis=1); print(n,'bp %+.0f t %+.1f'%(1e4*x.mean(),x.mean()/x.std()*len(x)**.5),'win',round((x>0).mean(),2),'1999-2012 %+.0f'%(1e4*x[:2012].mean()),'2013-26 %+.0f'%(1e4*x[2013:].mean()))
    x=e.loc[:,6:10].sum(axis=1); print('years d6-10',' '.join(f'{y%100:02d}:{1e4*z:+.0f}' for y,z in x.items()))
print('placebo months, days 6-10 t:',' '.join('%d:%+.1f'%(mo,(lambda x:x.mean()/x.std()*len(x)**.5)(ev(mo).loc[:,6:10].sum(axis=1))) for mo in range(2,13)))
