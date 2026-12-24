"""Luck checks for the frozen pieces: twins with random nights, other days' paths, random skipped days; delay; without the best."""
import csv, warnings, numpy as np, pandas as pd
warnings.filterwarnings("ignore")
from lib import G, stats, by_year
from nb import P, path, pnl, sh
from system import M, OFF, WIN
W=csv.writer(open("trials.csv","a",newline="")); rg=np.random.default_rng(22); N=1000
A={}
for t in ("NQ","ES"):
    p=P(G(t,None,"2026-12-12")); A[t]=p; days=p.days; late=days>="2023-01-01"
    band=np.mean([path(p,offset=o,mult=m,exit="vwap",last_entry=360) for o in OFF for m in M],0)
    noise=p.sig[:,-1]; z=np.r_[np.nan,(p.x[:,-1]/p.Cp-1)[:-1]]/noise
    w=np.where(z>-1,1.,np.where(z>-1.5,.5,0.))*~np.isnan(z)
    g,c=pnl(p,band); r=(g-c).to_numpy()
    # skipped days: same number of days, same size cut, drawn at random inside each volatility fifth, 2023-26 only
    q=pd.qcut(pd.Series(noise).rank(method="first"),5,labels=False).to_numpy()
    def twin_skip():
        x=np.ones(len(w))
        for i in range(5):
            k=np.flatnonzero((q==i)&late); x[k]=rg.permutation(w[k])
        return x
    s=lambda a: a.mean()/a.std()*252**.5
    got=s((r*w)[late]); tw=np.array([s((r*twin_skip())[late]) for _ in range(N)])
    print(f"{t} skip rule 2023-26: {s(r[late]):.2f} -> {got:.2f}; random skips median {np.median(tw):.2f}, 95% {np.quantile(tw,.95):.2f}, as good {np.mean(tw>=got):.3f}")
    # band: today's prices with the position path of another day of the same volatility fifth
    d=np.diff(p.fill,axis=1)[:,1:]/p.O[:,None]; turn=np.abs(np.diff(np.c_[np.zeros(len(band)),band],axis=1)).sum(1)*p.g.cost/p.O; bw=band*w[:,None]
    for nm,m in (("2017-22",~late),("2023-26",late)):
        got=s((r*w)[m]); tw=[]
        for _ in range(N):
            k=np.arange(len(w))
            for i in range(5): j=np.flatnonzero((q==i)&m); k[j]=rg.permutation(j)
            tw.append(s((np.nansum(bw[k][:,:-1]*d,1)-turn[k]*w[k])[m]))
        print(f"{t} band {nm}: {got:.2f}; other days' paths median {np.median(tw):.2f}, 95% {np.quantile(tw,.95):.2f}, as good {np.mean(np.array(tw)>=got):.3f}")
    # night
    e16=np.r_[np.nan,p.fill[:-1,78]]*p.roll; ng=np.nan_to_num((p.O/e16-1)*p.g.after_full); c2=2*p.g.cost/p.O
    v=np.mean([np.r_[False,(p.x[:,-1]<p.x[:,77-m//5])[:-1]] for m in WIN],0)*p.g.after_full
    for nm,m in (("2017-22",~late),("2023-26",late)):
        got=s((v*(ng-c2))[m]); tw=np.array([s((rg.permutation(v[m])*(ng-c2)[m])) for _ in range(N)])
        print(f"{t} night {nm}: {got:.2f}; always long {s((ng-c2)[m]):.2f}; no late selling {s(((1-v)*(ng-c2))[m]):.2f}; random nights 95% {np.quantile(tw,.95):.2f}, as good {np.mean(tw>=got):.3f}")
    # five minutes later on every order of the band
    lag=np.c_[np.zeros(len(band)),band[:,:-1]]; lag[:,-1]=0; g2,c2b=pnl(p,lag); print(f"{t} band filled five minutes later: 2017-22 {s(((g2-c2b).to_numpy()*w)[~late]):.2f}, 2023-26 {s(((g2-c2b).to_numpy()*w)[late]):.2f}")
    bh=(p.x[:,-1]/p.Cp-1); print(f"{t} buy and hold futures sharpe 2020+ {s(np.nan_to_num(bh)[days>='2020-01-01']):.2f}, 2023+ {s(np.nan_to_num(bh)[late]):.2f}; correlation with band {np.corrcoef(np.nan_to_num(bh),r*w)[0,1]:.2f}, night {np.corrcoef(np.nan_to_num(bh),v*ng)[0,1]:.2f}")
W.writerow(["luck","luck checks on the frozen pieces, no choice made","","",0])
