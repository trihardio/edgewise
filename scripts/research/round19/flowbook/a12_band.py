from core import *
P=Panel(); Tv,Q=(pd.read_parquet(HERE/f'data/T_{k}.parquet').astype(float) for k in ('v2','trend')); Tb=pd.read_parquet(HERE/'data/T_blind_t2.parquet').astype(float); S0="2022"
for nm,T in (('v2',Tv),('blind',Tb)):
    A=vol_target(P,T+Q)
    line(nm+' +trend VT',pnl(P,A),'a12',S0)
    if nm=='blind': line('  same maker',pnl_maker(P,A),'a12',S0); line('  same 2x',pnl(P,A,2),'a12',S0); continue
    line('  book only VT',pnl(P,vol_target(P,T)),'a12',S0)
    for b in (.0005,.001,.002,.004):
        B=band(P,A,b); x,tu=pnl(P,B,parts=True); W=B['2022':]; dW=(B-B.shift(1)).abs()['2022':]
        line(f'  band {b} to{tu["2022":].mean():.3f} n{(W.abs()>1e-4).sum(axis=1).mean():.0f}',x,'a12',S0); line('     maker',pnl_maker(P,B),'a12',S0)
