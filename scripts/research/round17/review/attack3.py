from engine import *
f=features(); w=pd.read_parquet(C/"w.parquet") if (C/"w.parquet").exists() else None
d=pd.read_parquet(C/"contrib.parquet"); x=d.sum(axis=1)
px=P("px0"); r=(px.shift(-1)/px-1)
btc=r["BTCUSDT"].fillna(0)
ok=(f["n"]>=30)&(f["med"]>=2e6)&f["live"]; ins=f["med"].where(ok).rank(axis=1,ascending=False)<=80
alt=r.where(ins).drop(columns=["BTCUSDT"]).mean(axis=1)
def ols(y,X):
    X=np.column_stack([np.ones(len(y))]+X); b,*_=np.linalg.lstsq(X,y,rcond=None); e=y-X@b; s2=e@e/(len(y)-X.shape[1]); se=np.sqrt(np.diag(s2*np.linalg.inv(X.T@X))); return b,b/se,e
# simple factor books on the same universe
ret=P("close").pct_change(fill_method=None)
def fac(sig):
    t=[position(target(f,k,score=lambda a,b,s=sig:s.where(a.notna()).rank(axis=1,pct=True)),h) for k in (40,80) for h in (7,14)]
    return pnl(sum(t)/4).net
mom30=P("close").pct_change(30,fill_method=None).shift(1); mom7=P("close").pct_change(7,fill_method=None).shift(1)
F={"mom30":fac(mom30),"mom7":fac(mom7),"lowvol":fac(-f["vol"]),"size":fac(f["med"]),"carry":fac(-f["fd"])}
for n,win in (("IS",IS),("OOS",OOS)):
    s=slice(*win); y=x.loc[s].to_numpy()
    b,t,e=ols(y,[btc.loc[s].to_numpy(),alt.loc[s].fillna(0).to_numpy()]); b1,t1,_=ols(y,[btc.loc[s].to_numpy()]); b2,t2,_=ols(y,[alt.loc[s].fillna(0).to_numpy()])
    print(n,f"beta BTC alone {b1[1]:+.3f} (t {t1[1]:.1f}) | beta alt alone {b2[1]:+.3f} (t {t2[1]:.1f}) alpha/yr {b2[0]*365:+.1%} t {t2[0]:.1f}")
    G=[F[k].loc[s].to_numpy() for k in F]; b,t,e=ols(y,[btc.loc[s].to_numpy(),alt.loc[s].fillna(0).to_numpy()]+G)
    print("   + factors: alpha/yr",f"{b[0]*365:+.1%} t {t[0]:.1f}",dict(zip(["btc","alt"]+list(F),[f"{q:+.2f}" for q in b[1:]])),"| factor Sharpes",{k:round(stats(F[k],win)['sharpe'],2) for k in F})
    dn=alt.loc[s]<alt.loc[s].quantile(0.05); up=alt.loc[s]>alt.loc[s].quantile(0.95); print("   mean day on worst 5% alt days",f"{x.loc[s][dn].mean():+.3%}","best 5%",f"{x.loc[s][up].mean():+.3%}")
# capacity
W=w.loc[IS[0]:OOS[1]]; med=f["med"].loc[W.index]; hv=P("hv0").loc[W.index]; dw=(W-W.shift(1).fillna(0)).abs()
for n,win in (("IS",IS),("OOS",OOS)):
    s=slice(*win); a=W.loc[s].abs(); m=a>1e-6; p=(a*1e5/med.loc[s]).where(m).stack(); o=(dw.loc[s]*1e5/hv.loc[s]).where(dw.loc[s]>1e-6).stack().replace(np.inf,np.nan).dropna()
    print(n,"names held/day",round(m.sum(axis=1).mean(),1),"max coin weight",f"{a.max().max():.1%}","pos$ median",round((a*1e5).where(m).stack().median()),"pos/ADV median, p99",f"{p.median():.5%} {p.quantile(.99):.4%}","order/first-hour vol p50 p99 max",f"{o.median():.4%} {o.quantile(.99):.3%} {o.max():.2%}","weight in coins ADV<$5M",f"{a.where(med.loc[s]<5e6).sum().sum()/a.sum().sum():.0%}", "order$ median",round((dw.loc[s]*1e5).where(dw.loc[s]>1e-6).stack().median()))
# cost break-even
bk=pd.read_parquet(C/"book1x.parquet")
for sl in (10,20,30,50):
    sp=pd.Series([2e-4 if c in MAJ else sl*1e-4 for c in w.columns],w.columns); q=pnl(w,slip=sp).net; print(f"alt slippage {sl} bps: IS {stats(q,IS)['sharpe']:.2f} OOS {stats(q,OOS)['sharpe']:.2f}")
# taker share through time
tk=P("taker").where(ins.shift(-1,fill_value=False)); print("taker share by year: median",tk.median(axis=1).groupby(tk.index.year).mean().round(4).to_dict(),"cross-sd",tk.std(axis=1).groupby(tk.index.year).mean().round(4).to_dict())
