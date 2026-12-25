"""Minute path of the dollar in yen around the Tokyo fix on pay days, and the quoted spread at each minute by year (Dukascopy minutes, Hugging Face copy)."""
from fxlib import *; from jpcal import *
def joined():
    a=hist('usdjpy'); b=panel()[['USDJPY_o','USDJPY_c']].dropna(how='all'); return pd.concat([a[:'2017-01-01 23:00'],b['2017-01-01 23:01':]]).sort_index()
def main():
    p=joined(); p.to_parquet(H/'data/uj.parquet'); C=Clock(p); J=bank_days('2001-01-04','2026-12-10'); g=(gotobi(J)>0).values
    ts=['06:00','07:30','08:00','08:30','09:00','09:15','09:30','09:40','09:45','09:50','09:52','09:53','09:54','09:55','09:56','09:57','09:58','10:00','10:05','10:10','10:15','10:20','10:30','10:45','11:00','11:30','12:00','13:00','15:00','17:00']
    P=pd.concat({t:C.at('Asia/Tokyo',J,t).USDJPY for t in ts},axis=1); P.to_parquet(H/'data/path.parquet')
    x=P.sub(P['09:55'],axis=0)*1e4; per=[(2001,2008),(2009,2016),(2017,2021),(2022,2026)]
    print('bp above the 09:55 price: pay days by period | other days all')
    for t in ts: print(t,' '.join('%+5.1f'%x[t][g&(J.year>=a)&(J.year<=b)].mean() for a,b in per),'| %+5.1f'%x[t][~g].mean())
    S=[]
    for f in sorted((H/'data/lop').glob('*.parquet')):
        d=pd.read_parquet(f).reset_index(); m=d.minute.dt.tz_convert('Asia/Tokyo'); k=(m.dt.hour>=7)&(m.dt.hour<16)
        d=d[k]; m=m[k]; S.append(pd.DataFrame(dict(day=m.dt.tz_localize(None).dt.normalize().values,hm=m.dt.strftime('%H:%M').values,sp=(1e4*d.spread_avg/d.close).values,o=d.open.values)))
    S=pd.concat(S); S.to_parquet(H/'data/spread.parquet'); print('spread months',len(list((H/'data/lop').glob('*.parquet'))))
    s=S[S.day.isin(J[g])]; T=['07:30','08:00','08:30','09:00','09:30','09:50','09:54','09:55','09:56','10:00','10:15','10:30','11:00','12:00','15:00']
    print('full spread in bp, median on pay days'); q=s[s.hm.isin(T)].groupby([s.day.dt.year,'hm']).sp.median().unstack()[T].round(2); print(q.to_string())
    print('mean all',s[s.hm.isin(T)].groupby('hm').sp.mean()[T].round(2).to_dict())
if __name__=='__main__': main()
