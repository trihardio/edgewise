"""Scheduled inflation as a factor: next N days of unlocks as a share of unlocked supply. Quartile books among covered coins, weekly overlap."""
from base import *
L=Lab(); S=pd.read_parquet(HERE/"data/supply.parquet").asfreq("D").ffill(); Q=(L.age>180)&(L.qv.rank(axis=1,ascending=False)<=60); alt=L.net.where(Q).mean(axis=1).fillna(0)
for N in (14,30,60,90):
    f=(S.shift(-N)/S-1).where(S>0).reindex(index=L.o.index,columns=L.o.columns)
    U=f.notna()&L.live&(L.qv>2e6)&(L.age>30); f=f.where(U)
    x=[f"N{N}",round(U["2021":].sum(axis=1).mean())]
    for lo,hi in ((-1,.0005),(.0005,.02),(.02,.05),(.05,.1),(.1,.2),(.2,.5),(.5,99)):
        m=(f>lo)&(f<=hi); d=L.net.where(m).mean(axis=1)-alt; d=d[m.sum(axis=1)>=2]; d=d["2021":]
        x.append(f"{lo:g}-{hi:g}: {d.mean()*1e4:+.0f}bp t{d.mean()/d.std()*len(d)**.5:+.1f} n{m['2021':].sum(axis=1).mean():.0f}")
    print(" | ".join(map(str,x)))
    for thr in (.05,.1,.2,.3):
        m=(f>thr); w=(1/L.vol).where(m); w=(w.clip(upper=1/.04)*.004).clip(upper=.1).fillna(0); g=w.sum(axis=1); w=w.div(g.clip(lower=1),axis=0); W=-w.rolling(3,min_periods=1).mean().where(L.live,0); g=-W.sum(axis=1)
        for k in (1,2):
            r=L.pnl(W,k)+g*alt-k*g.diff().abs().fillna(0)*15e-4; s=stat(r,"2021-01-01"); 
            if k==1: print("   thr",thr,"gross %.2f cagr %.1f sr %.2f dd %.1f"%(g["2021":].mean(),s["cagr"],s["sr"],s["dd"]),years(r["2021":]),end=" ")
        print("sr2x %.2f"%s["sr"])
