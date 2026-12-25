"""First 15 minutes of 300 random Report Day picks of 2017 to 2021 (the lab measured openings from 2022 only). -> data/early.parquet"""
import sys,time,numpy as np,pandas as pd; from pathlib import Path
H=Path(__file__).resolve().parent; sys.path.insert(0,"src"); from lemma.data import lse
from r6 import *; z=np.load(H.parents[1]/"round19/us_factory/data/meta.npz"); YS=z["YS"]
rd=E[E.rd&fresh(E.age,True)].copy(); rd["w"]=rdw(rd); rd["y"]=yr[rd.e0]; q=rd[(rd.w>.01)&rd.y.between(2017,2021)&(rd.src==1)].copy(); q["sym"]=[str(YS[j]).replace("-",".") for j in q.j]; have=set(pd.read_parquet(H.parents[1]/"round22/ndx_stocks_in_play/data/pairs.parquet",columns=["symbol"]).symbol); print("picks",len(q),"at LSE",q.sym.isin(have).sum()); q=q[q.sym.isin(have)].sample(300,random_state=7)
c=lse.client(); out=[]; miss=0; print("rows used today",c.usage()["rows"]["used_today"])
for r in q.itertuples():
    t0=time.time(); d=pd.Timestamp(days[r.e0]); u=lambda t:t.tz_localize("America/New_York").tz_convert("UTC").strftime("%Y-%m-%dT%H:%M:%S")
    for k in range(6):
        try: b=c.rows("us_stocks",r.sym,"1m",u(d+pd.Timedelta(minutes=570)),u(d+pd.Timedelta(minutes=586))); break
        except Exception as e:
            b=None
            if "404" in str(e) or "No stored" in str(e): b=[]; break
            time.sleep(6)
    if not b: miss+=1
    else: b=pd.DataFrame(b); b["j"],b["a0"],b["e0"],b["eo"],b["w"],b["hsc"],b["y"]=r.j,r.a0,r.e0,r.eo,r.w,r.hsc,r.y; out.append(b)
    time.sleep(max(0,1.3-(time.time()-t0)))
pd.concat(out).to_parquet(H/"data/early.parquet"); print("got",len(out),"missing",miss)
