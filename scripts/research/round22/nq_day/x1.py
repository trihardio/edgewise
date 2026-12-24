"""Design look 1 (2017-2022 only): cadence, offset, band width, exit, last entry, side. Appends to trials.csv."""
import csv, itertools, numpy as np
from lib import G, stats
from nb import P, path, pnl, sh
F=open("trials.csv","a",newline=""); W=csv.writer(F)
def log(part,desc,s1,s2,n=1): W.writerow([part,desc,s1,s2,n])
ps={t:P(G(t,None,"2023-01-01")) for t in ("NQ","ES")}
def run(p,offs,**k):
    pos=np.mean([path(p,offset=o,**k) for o in offs],0); g,c=pnl(p,pos); return g,c
def line(name,offs,**k):
    out=[]
    for t,p in ps.items():
        g,c=run(p,offs,**k); r=g-c
        out+= [f"{t} g{sh(g):5.2f} n{sh(r):5.2f} {r.mean()*252*100:5.1f}%"]
        log("x1",f"{t} {name}",round(sh(g),3),round(sh(r),3))
    print(f"{name:34s}"," | ".join(out))
print("offset alone, 30 min");  [line(f"o{o*5}",[o]) for o in range(6)]
print("cadence averaged over offsets")
for s in (1,2,3,6,12): line(f"every {s*5}m",range(s),step=s)
A=dict(step=6); O=range(6)
for m in (0.5,0.75,1.0,1.25,1.5,2.0): line(f"mult {m}",O,mult=m,**A)
for e in ("both","vwap","band","open","none"): line(f"exit {e}",O,exit=e,**A)
for l in (60,120,180,240,300,330,360): line(f"last entry {l}",O,last_entry=l,**A)
for f in (10,30,60,90,120): line(f"first check {f}",O,first=f,**A)
for s in (1,-1): line(f"side {s}",O,side=s,**A)
line("no gap adj",O,gapadj=False,**A)
