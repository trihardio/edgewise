"""Grain Flow: where the gap to the reviewer's book comes from, and what a week more delay does. Uses the lab's functions read-only (none of the calls below writes a file)."""
import sys; from pathlib import Path
HERE=Path(__file__).parent; sys.dont_write_bytecode=True; sys.path.insert(0,str(HERE.parent/"physical_weekly"))
import numpy as np, pandas as pd, crops as C
from book import F, six
from roll import *
import core as K
def go(FF,nm,**a):
    P=pool(FF); W,_=choose(P,**a); Q=scale(W); y=live(run(Q)); y2=run(Q,k=2.)[y.index[0]:]; y=y["1995":]; y2=y2["1995":]
    print(f"{nm:52s} n={len(FF):3d} {stat(y)} 2x {sr(y2):.2f} nobest {nobest(y):.2f} | to09 {sr(y[:'2009']):.2f} 10-17 {sr(y['2010':'2017']):.2f} 18-26 {sr(y['2018':]):.2f} 23-26 {sr(y['2023':]):.2f} | since 15 Jul 2025 {100*((1+y['2025-07-15':]).prod()-1):.1f}%",flush=True); return y
L=go(F,"lab, all versions"); f=pd.read_csv(HERE.parent/"physical_weekly/returns_grain_flow.csv",parse_dates=["date"]).set_index("date").ret; print("equals its file, biggest daily gap",round(float((L-f).abs().max()),7))
plain=[k for k in F if len(k.split())==2 and k.split()[0] in("insp","sales","shipped") and k.split()[1] in("4w","13w","26w","52w")]+["owed","blend insp","blend all sales"]+[k for k in F if "China" in k and k.startswith("insp")]
go({k:F[k] for k in plain},"lab signals, only the kinds I built")
go({k:v for k,v in F.items() if "corn+sorghum" not in k and "Pacific" not in k and "Gulf" not in k and "all wheat" not in k},"lab without the port and grain-mix versions")
go({k:v for k,v in F.items() if k.startswith(("insp","blend insp"))},"lab, inspections only"); go({k:v for k,v in F.items() if k.startswith(("sales","shipped","owed","sold","blend sales","blend shipped","blend owed","blend all"))},"lab, sales only")
V=K.versions(dayset=DAYS); M={k:pd.DataFrame({m:v[c] for c,ms in K.CROP.items() for m in ms}) for k,v in V.items()}
y=go(M,"my signals in the lab's machine"); print("corr with lab",round(y.corr(L),3))
for a,b in ((12,15),(19,8),(19,15)):
    G={}; C.inspections(G,lag=a); C.sales(G,lag=b); G={k:six(pd.DataFrame(v)) for k,v in G.items()}; go(G,f"lab signals again, inspections {a}d, sales {b}d")
G={}; C.inspections(G); C.sales(G); go({k:six(pd.DataFrame(v)) for k,v in G.items()},"same set at the claimed 12d and 8d")
