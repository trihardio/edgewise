from engine import *
from math import log, sqrt, e as EE
from statistics import NormalDist as N
d=pd.read_parquet(C/"contrib.parquet"); x=d.sum(axis=1); w=pd.read_parquet(C/"w.parquet"); f=features()
S=lambda a,b: stats(x,(a,b))
for a,b in (("2024-01-01","2024-06-30"),("2024-07-01","2026-11-30"),("2025-12-01","2026-11-30"),("2022-01-01","2023-12-31")):
    q=S(a,b); print(a,b,f"Sharpe {q['sharpe']:.2f} ret {q['ret']:+.1%} dd {q['mdd']:.1%}")
fp=P("fp0").reindex(columns=w.columns).fillna(0); cap=(w*(fp-fp.clip(-.005,.005))).sum(axis=1); y=(x+cap).loc[x.index]
for n,win in (("IS",IS),("OOS",OOS)): print(n,"daily funding capped at 0.5%:",f"Sharpe {stats(y,win)['sharpe']:.2f} ret {stats(y,win)['ret']:+.1%}")
hi=(fp.abs()>.005)
pn=d.loc[OOS[0]:].where(hi.loc[OOS[0]:],0).sum().sum(); print("OOS: whole pnl (price+funding) on coin-days with |funding|>0.5%/day",round(pn,3),"of",round(x.loc[OOS[0]:].sum(),3), "gross weight share",round((w.abs().where(hi,0).loc[OOS[0]:].sum().sum()/w.abs().loc[OOS[0]:].sum().sum()),4))
# deflated Sharpe on the design window: 54 versions, spread of their Sharpes from the original's own table
t=pd.read_csv(C.parents[1]/"out/book_v1.csv"); v=(t.sr/sqrt(365)).var(); print("versions",len(t),"median",round(t.sr.median(),2),"min",round(t.sr.min(),2),"max",round(t.sr.max(),2), "best 2x", round(t.sr_2x.max(),2))
g=0.5772; z=x.loc[IS[0]:IS[1]]
for n_ in (54,300):
    s0=sqrt(v)*((1-g)*N().inv_cdf(1-1/n_)+g*N().inv_cdf(1-1/(n_*EE))); sr=z.mean()/z.std()
    k=z.kurt()+3; p=N().cdf((sr-s0)*sqrt(len(z)-1)/sqrt(1-z.skew()*sr+(k-1)/4*sr*sr)); print("deflated Sharpe, trials",n_,"hurdle",round(s0*sqrt(365),2),"prob",round(p,3))
z=x.loc[OOS[0]:]; print("OOS t",round(z.mean()/z.std()*sqrt(len(z)),2),"skew",round(z.skew(),2),"kurt",round(z.kurt(),1),"worst day",f"{z.min():.2%}",str(z.idxmin().date()))
print("2021-22 LUNA long at the crash: weight",[f"{i.date()} {v:.3f}" for i,v in w.LUNAUSDT.loc["2022-05-08":"2022-05-13"].items()],"pnl",d.LUNAUSDT.loc["2022-05-01":"2022-05-20"].sum().round(3))
wl=d.loc["2026-11-20":"2026-11-30"].sum(axis=1); print("last 11 days",(wl*100).round(2).tolist())
