"""Clock miner: 10 pairs, every hour and fix, holding 20 minutes to 6 hours, 22 kinds of day. Rules chosen each January on earlier years by t after costs, traded the next year."""
from fxlib import *; from jpcal import *
import gc,sys
PS='usdjpy eurjpy gbpjpy audjpy eurusd gbpusd audusd usdchf usdcad nzdusd'.split()
SIDE=dict(usdjpy=.5,eurjpy=.6,gbpjpy=.8,audjpy=.8,eurusd=.45,gbpusd=.55,audusd=.7,usdchf=.7,usdcad=.6,nzdusd=.9)
B=pd.bdate_range('2002-09-02','2026-12-10'); B=B[~B.strftime('%m-%d').isin(['12-25','01-01','12-26'])]; Y=B.year.values
jb=bank_days(B[0],B[-1]); go=set((gotobi(jb)>0)[lambda s:s].index); M=pd.PeriodIndex(B,freq='M')
fwd=pd.Series(1,B).groupby(M).cumsum().values; n=pd.Series(1,B).groupby(M).transform('sum').values; bwd=fwd-n-1   # -1 = last business day
KIND={'pay':np.array([d in go for d in B]),'notpay':np.array([d not in go for d in B]),**{f'wd{k}':B.weekday==k for k in range(5)},**{f'last{k}':bwd==-k for k in range(1,5)},**{f'first{k}':fwd==k for k in range(1,4)},
 'qend':(bwd==-1)&(B.month%3==0),'monthend_not_q':(bwd==-1)&(B.month%3!=0),'jobs':(B.weekday==4)&(B.day<=7),'mid15':np.array([(d.day>=13)and(d.day<=17) for d in B]),'pay_fri':np.array([(d in go)and d.weekday()==4 for d in B]),'pay_mid':np.array([(d in go)and 9<=d.day<=26 for d in B]),'all':np.ones(len(B),bool)}
AS=['08:00','09:00','09:30','09:54','10:15','11:00','12:00','13:00','14:00','15:00']; LO=['07:00','08:00','09:00','10:00','10:30','11:00','12:00','13:00','13:14','14:00','15:00','15:30','15:59','16:30','17:00','18:00','19:00','20:00']
def clean(o):
    s=o.dropna(); m=s.rolling(11,center=True,min_periods=1).median(); return s[(np.log(s/m)).abs()<.015]
ret=[];meta=[]
for p in PS:
    c=p.upper(); h=hist(p)[[c+'_o']]
    if c in PAIRS: l=panel()[[c+'_o']].dropna(); h=pd.concat([h[:'2017-01-01 23:00'],l['2017-01-01 23:01':]]).sort_index()
    h=clean(h[c+'_o']).to_frame(); C=Clock(h)
    for z,T in (('Asia/Tokyo',AS),('Europe/London',LO)):
        X=np.column_stack([C.at(z,B,t)[c].values for t in T])
        mins=[int(t[:2])*60+int(t[3:]) for t in T]
        for i in range(len(T)):
            for j in range(i+1,len(T)):
                if mins[j]-mins[i]<=360: ret.append((X[:,j]-X[:,i]).astype('float32')); meta.append((p,z[-6:],T[i],T[j],SIDE[p]))
    del C,h; gc.collect(); print(p,len(meta),flush=True)
R=np.array(ret)*1e4; R[np.abs(R)>400]=np.nan; np.save(H/'data/fx7_R.npy',R); pd.DataFrame(meta,columns=['p','z','a','b','c']).to_parquet(H/'data/fx7_meta.parquet'); pd.DataFrame(KIND,index=B).to_parquet(H/'data/fx7_kind.parquet')
