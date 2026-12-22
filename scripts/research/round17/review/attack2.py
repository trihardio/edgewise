from engine import *
import sys
f=features(); a=pd.read_parquet(C/"book1x.parquet")
ws=[position(target(f,t),h) for t in (40,80) for h in (7,14)]
w=sum(ws)/4; w.to_parquet(C/"w.parquet")
_,d=pnl(w,detail=True); d=d.loc[IS[0]:OOS[1]]; d.to_parquet(C/"contrib.parquet"); x=d.sum(axis=1)
def line(nm,x):
    i,o=stats(x,IS),stats(x,OOS); print(f"{nm:38s} IS {i['sharpe']:5.2f} {i['ret']:+7.1%} | OOS {o['sharpe']:5.2f} {o['ret']:+7.1%}")
line("netted book",x)
for win,n in ((IS,"IS"),(OOS,"OOS")):
    z=x.loc[win[0]:win[1]]; c=d.loc[win[0]:win[1]]; pc=c.sum(); tot=z.sum()
    s=z.sort_values()
    print(n,"total",round(tot,3),"best10 days",round(s.iloc[-10:].sum(),3),"worst10",round(s.iloc[:10].sum(),3),"| top5 coins",{k:round(v,3) for k,v in pc.nlargest(5).items()},"worst5",{k:round(v,3) for k,v in pc.nsmallest(5).items()})
    print("  coins",int((pc!=0).sum()),"profitable",f"{(pc>0).sum()/(pc!=0).sum():.0%}","sum top10 coins",round(pc.nlargest(10).sum(),3),"| top coin-days",[(str(k[0].date()),k[1],round(v,4)) for k,v in c.stack().nlargest(5).items()])
    y=z.drop(s.index[-10:]); print("  Sharpe w/o best 10 days",round(y.mean()/y.std()*365**.5,2),"  w/o best & worst 10",round(z.drop(s.index[-10:]).drop(s.index[:10]).pipe(lambda q:q.mean()/q.std()*365**.5),2), " drop top10 coins", round(c.drop(columns=pc.nlargest(10).index).sum(axis=1).pipe(lambda q:q.mean()/q.std()*365**.5),2))
# clip single-coin daily returns
px=P("px0"); r=(px.shift(-1)/px-1).fillna(0)
for cap in (0.5,0.25):
    adj=(w*(r.clip(-cap,cap)-r)).sum(axis=1); line(f"coin daily return clipped at {cap:.0%}",x+adj.loc[x.index])
# dead coins
import json
u=pd.read_csv(C.parents[2]/"round16/p2_data/universe.csv",parse_dates=["last_traded_bar"]); u=u[(u.exchange=="binance")&~u.not_a_coin]
dead=u[u.dead].set_index("symbol").last_traded_bar
dcols=[c for c in d if c in dead.index]; print("dead coins traded",int((d[dcols]!=0).any().sum()),"pnl dead IS",round(d[dcols].loc[:IS[1]].sum().sum(),3),"OOS",round(d[dcols].loc[OOS[0]:].sum().sum(),3))
for n in (3,7,14,30,60):
    m=pd.DataFrame({c:(d.index>=(dead[c]-pd.Timedelta(days=n)).floor("D")) for c in dcols},index=d.index); q=(d[dcols].where(m,0)); 
    print(f"  last {n}d of life: pnl IS {q.loc[:IS[1]].sum().sum():+.4f} OOS {q.loc[OOS[0]:].sum().sum():+.4f} long {q.where(w[dcols].loc[d.index]>0,0).sum().sum():+.4f} short {q.where(w[dcols].loc[d.index]<0,0).sum().sum():+.4f}")
# halted / stale at the trading hour
hv=P("hv0"); dw=(w-w.shift(1).fillna(0)).abs().loc[d.index]; st=~(hv.loc[d.index]>0)
print("traded weight at an hour with no volume:",f"{(dw.where(st,0)).sum().sum()/dw.sum().sum():.3%}", "exits of ended coins", f"{dw.where(~P('alive').loc[d.index],0).sum().sum()/dw.sum().sum():.3%}")
