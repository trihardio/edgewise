"""The strictest chain: facts, signs AND the risk layer are all chosen each 1 January from earlier days. Plus the grid's top-10 chain."""
from core import *; from v2 import SETS,trend
import a8_roll as R
P=Panel(); L=lambda k:pd.read_parquet(HERE/f'data/T_{k}.parquet').astype(float); Q=L('trend'); f=lambda X:band(P,vol_target(P,X),.002); LAY={'none':lambda X:X,'trend':lambda X:X+Q,'vt':f,'trend+vt':lambda X:f(X+Q)}
C=pd.read_parquet(HERE/'data/cand_t1.parquet'); G10=pd.DataFrame(0.,P.idx,P.cols); pick={}
for y in range(2021,2027):
    past=C['2020-09':f'{y-1}-12-31']; pick[y]=list((past.mean()/past.std()).nlargest(10).index)
    T=0
    for n in pick[y]: s,u,h,q=n.split('|'); T=T+R.build(P,(s,u,h,float(q)))/10
    a,b=P.idx.searchsorted(pd.Timestamp(f'{y}-01-01',tz='UTC')),P.idx.searchsorted(pd.Timestamp(f'{y+1}-01-01',tz='UTC')); G10.iloc[a-1:b-1]=T.iloc[a-1:b-1]
G10.iloc[-1]=T.iloc[-1]; G10.astype(np.float32).to_parquet(HERE/'data/T_grid10.parquet')
live=pd.read_parquet(HERE/'data/base_T.parquet').astype(float); H={k:pnl(P,fn(live)) for k,fn in LAY.items()}          # the layer is judged on the old live book's past only
ch={}
for y in range(2022,2027): ch[y]=max(H,key=lambda k:g(H[k]['2020-09':f'{y-1}-12-31']))
print('layer picked',ch)
for nm,X in(('blind machine',L('blind_t2')),('grid top 10',G10)):
    D={k:LAY[k](X) for k in LAY}; W=pd.concat([D[ch[y]].iloc[P.idx.searchsorted(pd.Timestamp(f'{y}-01-01',tz='UTC'))-1:P.idx.searchsorted(pd.Timestamp(f'{y+1}-01-01',tz='UTC'))-1 if y<2026 else None] for y in ch]).reindex(P.idx).fillna(0)
    line(nm+' alone',pnl(P,X),'a17','2022')
    for k in(1,2): line(f'  layer picked by year, {k}x cost',pnl(P,W,k),'a17','2022')
    line('  same, resting orders',pnl_maker(P,W),'a17','2022'); line('  always trend+vt',pnl(P,D['trend+vt']),'a17','2022')
    pnl(P,W)['2022':].rename('ret').rename_axis('date').to_csv(HERE/f"returns_flow_{'machine' if nm[0]=='b' else 'grid10'}.csv")
