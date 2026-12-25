import rebuild as b, pandas as pd, numpy as np, warnings; warnings.filterwarnings('ignore')
D='scripts/research/round23/wildcard/data/'
d=pd.read_parquet(D+'lop/2023-02.parquet',columns=['open','spread_avg','n']); t=(d.open*1000); print('duka opens off the 0.001 grid: %.2f'%((t-t.round()).abs()>.05).mean())
p=b.rd('tk_USDJPY'); dp=b.rd('dtk_USDJPY'); sp=b.rd('stk_USDJPY'); on=b.tag.notna().values; yr=b.yr
g=((p/dp-1)*1e4)[(yr>=2017)&on]; c=['08:00','08:30','09:00','09:30','09:54','09:55','09:56','10:05','10:15','10:20','10:30']
print('LSE minus Dukascopy bp, pay days 2017+, mean by minute'); print(g[c].mean().round(2).to_dict()); print('median',g[c].median().round(2).to_dict())
for a,z in ((2017,2019),(2020,2022),(2023,2026)): print(a,z,g[c][(g.index.year>=a)&(g.index.year<=z)].mean().round(2).to_dict())
h=((p/dp-1)*1e4)[(yr>=2017)&~b.bank.values]; c2=['08:30','09:00','09:30','09:55','10:30','11:00','12:00','15:00']; print('holidays',h[c2].mean().round(2).to_dict())
s=(sp/dp*1e4); print('spread bp hol 2017+',s[(yr>=2017)&~b.bank.values][c2].mean().round(2).to_dict()); print('spread bp pay 2017+',s[(yr>=2017)&on][c].mean().round(2).to_dict())
# gross moves both sources, same days
def mv(q,e,x,m): r=(q[x]/q[e]-1)[m]*1e4; return f'{r.mean():.2f} (t {r.mean()/r.std()*len(r.dropna())**.5:.1f}, n {r.count()})'
m=on&(yr>=2017)&p['09:55'].notna().values&dp['09:55'].notna().values
for e,x in (('08:00','09:55'),('08:30','09:55'),('09:15','09:55'),('09:54','09:55'),('09:55','09:56'),('09:55','10:05'),('09:55','10:20'),('09:56','10:20')): print(e,x,'LSE',mv(p,e,x,m),'| Duka',mv(dp,e,x,m))
m=on&(yr<2017)
for e,x in (('08:30','09:55'),('09:55','09:56'),('09:55','10:20')): print(e,x,'Hist 2001-08',mv(p,e,x,m&(yr<2009)),'| 09-16',mv(p,e,x,m&(yr>=2009)))
