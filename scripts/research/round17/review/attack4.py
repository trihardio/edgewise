from engine import *
import engine
f=features(); d=pd.read_parquet(C/"contrib.parquet"); x=d.sum(axis=1); rng=np.random.default_rng(17)
def line(nm,x):
    i,o=stats(x,IS),stats(x,OOS); print(f"{nm:40s} IS {i['sharpe']:5.2f} {i['ret']:+7.1%} | OOS {o['sharpe']:5.2f} {o['ret']:+7.1%}")
# 1 truncation: recompute the weights with every input cut at D-1 for 20 random days
base=[target(f,t) for t in (40,80)]; days=rng.choice(pd.date_range("2020-10-01","2026-11-30",tz="UTC"),20); worst=0
full={k:P(k) for k in ("qv","close","taker","fsum")}; real=engine.P
for D in days:
    D=pd.Timestamp(D); D=D if D.tz else D.tz_localize("UTC")
    engine.P=lambda k:(full[k].loc[full[k].index<D].reindex(full[k].index) if k in full else real(k))
    g=features(); worst=max([worst]+[(target(g,t).loc[D]-b.loc[D]).abs().max() for t,b in zip((40,80),base)])
engine.P=real; print("truncation: largest weight difference over 20 days x 2 books",worst)
# 2 placebo: random, slowly moving scores through the same machinery (top 80, 7 days)
n=40; sh=[]
for i in range(n):

    # noise smoothed with a 5-day half-life; turnover is not matched to the real book, so its mean is dragged down by cost
    z=pd.DataFrame(rng.standard_normal(f["tk"].shape,dtype="float32"),f["tk"].index,f["tk"].columns).ewm(halflife=5).mean()
    y=pnl(position(target(f,80,score=lambda a,b:z.where(a.notna()).rank(axis=1,pct=True)),7)).net
    sh.append((stats(y,IS)["sharpe"],stats(y,OOS)["sharpe"]))
sh=np.array(sh); print("placebo top80/7d Sharpe mean",sh.mean(0).round(2),"sd",sh.std(0).round(2),"max",sh.max(0).round(2))
# 3 block bootstrap
for n_,win in (("IS",IS),("OOS",OOS)):
    y=x.loc[win[0]:win[1]].to_numpy(); L=20; k=len(y)//L; s=[]
    for _ in range(4000):
        q=np.concatenate([y[i:i+L] for i in rng.integers(0,len(y)-L,k)]); s.append(q.mean()/q.std()*365**.5)
    print(n_,"block-bootstrap Sharpe 5/50/95%",np.percentile(s,[5,50,95]).round(2))
# 4 shapes of the signal
tk=P("taker"); own=(tk.rolling(7,min_periods=5).mean()-tk.rolling(90,min_periods=30).mean()).shift(1)
line("taker minus own 90d mean + funding",book(dict(f,tk=own)).net)
slow=tk.rolling(90,min_periods=30).mean().shift(1); line("slow 90d taker level + funding",book(dict(f,tk=slow)).net)
no=pd.DataFrame(True,f["med"].index,f["med"].columns); no[["BNBUSDT","TRXUSDT","BTCUSDT","ETHUSDT"]]=False; line("without BTC ETH BNB TRX",book(f,mask=no).net)
line("equal weight in legs",book(dict(f,vol=f["vol"]*0+1)).net); line("vol floor 3%",book(dict(f,vol=f["vol"].clip(lower=.03))).net)
line("volume floor $10M",book(f,minq=1e7).net); line("signal one day older",book(dict(f,tk=f["tk"].shift(1),fd=f["fd"].shift(1))).net); line("signal 7 days older",book(dict(f,tk=f["tk"].shift(7),fd=f["fd"].shift(7))).net)
h=x.groupby([x.index.year,(x.index.month-1)//6+1]).sum(); print("by half-year"," ".join(f"{a}H{b}:{v:+.1%}" for (a,b),v in h.items()))
w=pd.read_parquet(C/"w.parquet"); print("funding pnl: share from |daily funding|>0.5%/day", round(((-w*P('fp0').reindex(columns=w.columns)).where(P('fp0').reindex(columns=w.columns).abs()>.005,0)).loc[IS[0]:].sum().sum()/(-w*P('fp0').reindex(columns=w.columns)).loc[IS[0]:].sum().sum(),2), "orders/day >$5 at 100k", round(((w-w.shift(1)).abs()>5e-5).loc["2024":].sum(axis=1).mean(),1))
