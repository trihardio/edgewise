"""Month-end hedging at the London fix: when US shares rose in the month, foreign holders must sell dollars before 16:00 on the last business day. Move of the dollar against 5 currencies, by the S&P's month so far (known the evening before)."""
from fxlib import *
R=np.load(H/'data/fx7_R.npy'); m=pd.read_parquet(H/'data/fx7_meta.parquet'); K=pd.read_parquet(H/'data/fx7_kind.parquet'); B=K.index
spx=(1+pd.read_parquet(H.parents[1]/'round21/index_options/data/panel.parquet',columns=['spx']).spx.fillna(0)).cumprod()  # the column holds daily returns
sp=spx.reindex(B,method='ffill').shift(1); prevm=spx.resample('ME').last(); base=pd.Series([prevm.asof(pd.Timestamp(d.year,d.month,1)-pd.Timedelta(days=1)) for d in B],B); mtd=np.log(sp/base)
f=lambda v:'%+5.1f/%+4.1f(%d)'%st(np.asarray(v)/1e4); SG=dict(eurusd=-1,gbpusd=-1,audusd=-1,nzdusd=-1,usdjpy=1,usdchf=1,usdcad=1)
def usd(a,b,ps=tuple(SG)): 
    x=[SG[p]*R[m.index[(m.p==p)&(m.z=='London')&(m.a==a)&(m.b==b)][0]] for p in ps]; return pd.Series(np.nanmean(x,0),B)
for lab,k in (('last day',K.last1),('day before',K.last2),('last day of a quarter',K.qend),('ordinary days',~K.last1&~K.last2)):
    print(lab)
    for a,b in (('10:00','15:59'),('13:14','15:59'),('14:00','15:59'),('15:00','15:59'),('15:59','16:30'),('15:59','18:00')):
        x=usd(a,b); up=mtd>0; 
        print('  ',a,b,'shares up',f(x[k&up]),'down',f(x[k&~up]),'| signed by shares: 2002-13',f((-np.sign(mtd)*x)[k&(B.year<2014)]),'2014-26',f((-np.sign(mtd)*x)[k&(B.year>=2014)]),'| month move >3%',f((-np.sign(mtd)*x)[k&(mtd.abs()>.03)]),'slope t %.1f'%(lambda c,n:c*((n-2)/(1-c*c))**.5)(x[k].corr(mtd[k]),int(k.sum())))
