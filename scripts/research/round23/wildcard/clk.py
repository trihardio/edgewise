"""Which clock is the HistData copy on? Jobs-report minute in summer and winter by year, reading label minus 5 hours as New York time."""
from fxlib import *; import sys, collections
s=sys.argv[1] if len(sys.argv)>1 else 'usdjpy'
h=pd.read_parquet(H/f'data/h_{s}.parquet'); R=np.log(h.close/h.open).abs(); R.index=R.index-pd.Timedelta(hours=5)
for y in range(2001,2026):
    o=[]
    for ms in ((1,2,12),(5,6,7,8,9)):
        a=collections.Counter()
        for d in [d for d in pd.bdate_range(f'{y}-01-01',f'{y}-12-31') if d.weekday()==4 and d.day<=7 and d.month in ms]:
            x=R[d+pd.Timedelta(hours=7):d+pd.Timedelta(hours=9,minutes=45)]
            if len(x): k=x.idxmax(); a[k.strftime('%H:%M')]+=1
        o.append(a.most_common(2))
    fr=pd.Series(R.index[(R.index.year==y)]); f=fr[fr.dt.dayofweek==4]; l=f.groupby(f.dt.date).max().dt.strftime('%H:%M'); mth=pd.to_datetime(l.index).month
    print(y,'winter',o[0],'summer',o[1],'Friday last bar winter',l[mth.isin([1,2,12])].mode().tolist()[:1],'summer',l[mth.isin([6,7,8])].mode().tolist()[:1])
