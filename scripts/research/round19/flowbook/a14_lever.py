"""What leverage can it carry? Hourly path inside each day (highs against shorts, lows against longs at once = worst case),
maintenance margin 5% of gross, block bootstrap for the chance of losing half, and the same with half the edge gone."""
from core import *
P=Panel(); T,Q,Tb=(pd.read_parquet(HERE/f'data/T_{k}.parquet').astype(float) for k in('v2','trend','blind_t2')); S0='2022'
H1=HERE.parents[1]/'round16/p2_data/binance/1h'
rng=np.random.default_rng(5)
def boot(x,L,days,n=4000,half=False,blk=20):
    x=x.to_numpy(); x=x-(x.mean()/2 if half else 0); k=days//blk+1; ix=(rng.integers(0,len(x)-blk,(n,k))[:,:,None]+np.arange(blk)).reshape(n,-1)[:,:days]
    e=np.cumprod(np.clip(1+L*x[ix],0,None),1); return (e.min(1)<.5).mean(),np.median(e[:,-1])-1,((e/np.maximum.accumulate(np.maximum(e,1),1)).min(1)<.5).mean()
for nm,X in(('v2',T+Q),('blind',Tb+Q)):
    A=band(P,vol_target(P,X),.002); x=pnl(P,A)[S0:]; W=A.shift(1).fillna(0)
    if nm=='v2': x.rename('ret').rename_axis('date').to_csv(HERE/'returns_flow_v2.csv'); pnl(P,band(P,X,.002))[S0:].to_csv(HERE/'out/v2_novt.csv')
    else: x.rename('ret').rename_axis('date').to_csv(HERE/'returns_flow_blind.csv')
    lo=np.zeros((len(P.idx),24)); cl=np.zeros_like(lo); wn=W.to_numpy()
    for j in np.nonzero((np.abs(wn)>1e-4).any(0))[0]:
        d=pd.read_parquet(H1/f"{P.cols[j].split(':')[1]}.parquet",columns=['high','low','close']); d=d[d.index>='2021-12-31']; day=P.idx.get_indexer(d.index.floor('D')); ok=day>=0; day,h=day[ok],d.index.hour.to_numpy()[ok]
        o=P.o.to_numpy()[day,j]; w=wn[day,j]; bad=np.where(w>0,d['low'].to_numpy()[ok],d['high'].to_numpy()[ok])
        np.add.at(lo,(day,h),np.nan_to_num(w*(bad/o-1))); np.add.at(cl,(day,h),np.nan_to_num(w*(d['close'].to_numpy()[ok]/o-1)))
    i=P.idx>=pd.Timestamp('2022-01-01',tz='UTC'); lo,cl=pd.DataFrame(lo[i],P.idx[i]),pd.DataFrame(cl[i],P.idx[i]); gr=A.abs().sum(axis=1).shift(1)[i]
    print(f"== {nm}: gross mean {gr.mean():.2f} max {gr.max():.2f}; worst hour-close inside a day {cl.min(axis=1).min()*100:.1f}% on {cl.min(axis=1).idxmin().date()}; worst case at highs/lows {lo.min(axis=1).nsmallest(3).mul(100).round(1).to_dict()}")
    print('2025-10-10/11 day returns',x['2025-10-09':'2025-10-12'].mul(100).round(2).tolist(),'worst case intraday',lo.min(axis=1)['2025-10-10':'2025-10-11'].mul(100).round(1).tolist())
    for L in(1,2,3,4,5,6):
        y=L*x; s=stat(y); liq=((1+L*lo.min(axis=1))<.05*L*gr).sum(); q1=boot(x,L,365); q3=boot(x,L,1095); h3=boot(x,L,1095,half=True)
        print(f"  {L}x gross~{L*gr.mean():.1f} vol {s['vol']:.0f} cagr {s['cagr']:.0f}% dd {s['dd']:.0f}% worst day {y.min()*100:.0f}% margin calls {liq} | P(lose half in 1y) {q1[0]*100:.1f}% 3y {q3[0]*100:.1f}% P(dd>50% 3y) {q3[2]*100:.1f}% | half edge: 3y median {h3[1]*100:.0f}% P(lose half) {h3[0]*100:.1f}% P(dd>50%) {h3[2]*100:.1f}% | {years(y)}")
