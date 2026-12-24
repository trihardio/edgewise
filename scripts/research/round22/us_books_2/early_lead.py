"""Where does 'reports released a week early' come from, and does it hold? Picks and whole band, against IWM."""
import numpy as np, pandas as pd
from pathlib import Path
L=Path(__file__).resolve().parents[2]/"round21/filing_drift_2/data"
z=np.load(Path(__file__).resolve().parents[2]/"round19/us_factory/data/meta.npz",allow_pickle=True); yr=z["days"].astype("datetime64[Y]").astype(int)+1970
def tab(v):
    e=np.load(L/f"ev_{v}.npz"); nm=[str(x) for x in e["names"]]; d=pd.DataFrame({k:e[k] for k in ("a","j","mc","px","hs","y5","y10","y21","y42","y63")}); X=e["X"]
    d["dl"]=X[:,nm.index("f_dlate")]; d["late"]=X[:,nm.index("f_late")]; d["y"]=yr[d.a]
    try: d["g"]=np.load(L/f"sc_{v}_full3.npz")["grand"]
    except FileNotFoundError: d["g"]=np.load(L/f"sc_{v}_full.npz")["grand"]
    return d[(d.mc>=5e7)&(d.px>=2)&(d.hs<.015)]
if __name__=="__main__":
    for v in ("base","qo","po"):
        d=tab(v)
        for lo,hi in ((5e7,3e8),(3e8,2e9),(5e7,2e9)):
            b=d[(d.mc>=lo)&(d.mc<hi)&(d.y>=2014)]
            for c in (0,.9,.97,.98):
                x=b[b.g>c]; o=[]
                for lab,m in (("<=-14",x.dl<=-14),("<=-7",x.dl<=-7),("-6..-3",(x.dl>-7)&(x.dl<=-3)),("-2..2",x.dl.abs()<=2),(">=7",x.dl>=7)):
                    q=x[m].y21.dropna(); r=x[~m].y21.dropna(); o.append(f"{lab}: n{len(q)} {100*q.mean():+.1f} v {100*r.mean():+.1f} t{(q.mean()-r.mean())/np.sqrt(q.var()/len(q)+r.var()/len(r)):+.1f}")
                print(v,f"{lo:.0e}-{hi:.0e} g>{c}"," | ".join(o))
