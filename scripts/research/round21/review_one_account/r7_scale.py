"""Size check: does each daily trade list have the same size as its return file?"""
from r1_books import *
import r3_cfg as C
days=pd.date_range('2022-01-01','2026-11-30')
for b in ('flow_v2','flow_machine','ml_book','picker','miner'):
    T=pd.read_parquet(L+f'T_{b}.parquet'); g,c,_,_,_=simT(T); f=load(C.path(b)).reindex(days)
    for k in (1.,):
        d=daily(g-c).reindex(days); print(b,'corr',round(d.corr(f),4),'slope file on replay',round(np.polyfit(d,f,1)[0],3),'gross',T.abs().sum(axis=1)['2022':].groupby(T['2022':].index.year).mean().round(2).tolist(),'replay',st(d),'file',st(f),'slope by year',[round(np.polyfit(d[str(y)],f[str(y)],1)[0],2) for y in range(2022,2027)])
