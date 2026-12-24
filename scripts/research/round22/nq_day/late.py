"""Orders 5, 10 and 15 minutes late (free futures quotes run behind), the two halves of the book as files, chance of a deep fall, trials."""
import warnings, numpy as np, pandas as pd
warnings.filterwarnings("ignore")
from lib import G, D, HERE, stats, by_year
from nb import P, path, pnl, sh
from system import M, OFF, WIN, chain, pieces
from book import USE, simulate, parts
R,_=pd.read_pickle(D/"streams.pkl"); R=R[:"2026-12-11"]; r,ws=chain(R,use=USE)
def late(k):
    X=R[USE].copy()
    for t in ("NQ","ES"):
        p=P(G(t,None,"2026-12-12")); q=parts(p)
        for nm in ("band","fade"):
            a=q[nm]; b=np.c_[np.zeros((len(a),k)),a[:,:-k]] if k else a.copy(); b[:,-1]=0; X[f"{t}.{nm}"]=np.subtract(*pnl(p,b))
        px=pd.DataFrame(p.g.open).bfill(axis=1).to_numpy(); e=np.r_[np.nan,px[:-1,264+k]]*p.roll      # late entry at 16:00 + k bars, late exit at 09:30 + k bars
        X[f"{t}.night"]=np.nan_to_num(q["night"]*(px[:,186+k]/e-1-2*p.g.cost/p.O))
        e1=p.fill[:,1+k]; X[f"{t}.orb"]=np.nan_to_num(R[f"{t}.orb"]-q["orb"]*(e1-p.fill[:,1])/p.O)
    return chain(R,use=USE,Rc=X)[0]
for k in (0,1,2,3): x=late(k); print(f"late {k*5} min: cagr {stats(x)['cagr']} sharpe {sh(x):.2f}, 2023-26 {sh(x['2023':]):.2f}")
ps={k:P(G(k,None,"2026-12-12")) for k in ("NQ","ES")}
for nm,keep in (("day",("band","fade","orb")),("night",("night",))):
    w=ws.copy(); w.loc[[c for c in w.index if c.split(".")[1] not in keep]]=0
    x=simulate(ps,w,1e5,1); x.index.name="date"; x.rename("ret").round(8).to_csv(HERE/f"part_{nm}.csv"); print(nm,stats(x),"2023-26",round(sh(x["2023":]),2),by_year(x))
x=pd.read_csv(HERE/"returns_nasdaq_day_book.csv",index_col=0,parse_dates=True).ret.to_numpy(); n=len(x)
for L in (1,2,3):
    d=[]; 
    for s in range(2000):
        g=np.random.default_rng(s); i=(g.integers(0,n,n//10)[:,None]+np.arange(10)).ravel()%n; e=np.cumprod(1+L*x[i]); d.append((e/np.maximum.accumulate(e)-1).min())
    print(f"{L}x: typical worst fall {np.median(d)*100:.0f}%, 1 in 20 {np.quantile(d,.05)*100:.0f}%, chance of -50% {np.mean(np.array(d)<-.5)*100:.1f}%")
T=pd.read_csv("trials.csv"); print("trials",int(T.n.sum()),"rows",len(T)); print(ws.to_string())
