"""Reviewer: raw contracts -> daily same-contract change, annual carry, roll flags. Own code, own parsing."""
import pandas as pd, numpy as np, pathlib
L=pathlib.Path(__file__).parent.parent/'macro'/'data'; O=pathlib.Path(__file__).parent/'data'
names=list(pd.read_parquet(L/'e_px.parquet').columns)
import sys
if len(sys.argv)>1: names=list(dict.fromkeys(list(pd.read_parquet(L/'p_px.parquet').columns)+['RUR','ETHEREUM','CNH','IRS','FTSECHINAH']))   # wide: nothing removed for cost or by choice
def yrs(c): c=str(int(c)); return int(c[:4])+(int(c[4:6])-.5)/12
chg,car,px,roll={}, {}, {}, {}
for n in names:
    d=pd.read_parquet(L/'mult'/f'{n}.pq'); d.index=pd.DatetimeIndex(d.index).normalize(); d=d[~d.index.duplicated(keep='last')]
    d=d[d.PRICE.notna()&(d.index.day_of_week<5)]   # Sunday-evening stubs must go before differencing
    same=d.PRICE_CONTRACT==d.PRICE_CONTRACT.shift()
    prevfwd=d.FORWARD.shift().where(d.FORWARD_CONTRACT.shift()==d.PRICE_CONTRACT)
    c=(d.PRICE-d.PRICE.shift()).where(same, d.PRICE-prevfwd)   # NaN if the new contract had no price the day before
    chg[n]=c; px[n]=d.PRICE; roll[n]=(~same).astype(float)
    dt=(d.CARRY_CONTRACT.map(yrs)-d.PRICE_CONTRACT.map(yrs)).where(d.CARRY.notna())
    car[n]=((d.PRICE-d.CARRY)/dt)     # carry = value of holding = -(slope) ; near contract above far => positive
idx=pd.bdate_range('1970-01-01','2024-03-29')
for k,v in dict(chg=chg,carry=car,px=px,roll=roll).items():
    f=pd.DataFrame(v); f=f.reindex(idx); f.to_parquet(O/f'my_{k}{'_wide' if len(sys.argv)>1 else ''}.parquet')
if len(sys.argv)>1: sys.exit()
p=pd.read_parquet(L/'p_chg.parquet').reindex(columns=names); m=pd.DataFrame(chg).reindex(p.index)
r=[(n,m[n].corr(p[n]),m[n].notna().sum(),p[n].notna().sum(),(m[n].sum(),p[n].sum())) for n in names]
print('min corr with lab changes'); print(pd.DataFrame(r).sort_values(1).head(8).to_string())
q=pd.read_parquet(L/'p_carry.parquet').reindex(columns=names); m=pd.DataFrame(car).reindex(q.index)
r=[(n,m[n].corr(q[n]),(m[n]/q[n]).median(),q[n].notna().sum()) for n in names]; print(pd.DataFrame(r).sort_values(1).head(8).to_string())
for k in ['spr','fwdgap']: print(k,pd.read_parquet(L/f'p_{k}.parquet')[['US10','CRUDE_W','EUR','AEX']].describe().round(4).head(8).to_string())
