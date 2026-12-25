"""Daily returns of the day half in every honest reading of the text, 1x and 2x costs, for the account simulator and for the spread of results."""
from gap import *
VAR={"mine":dict(),"lab_reading":dict(lab_theta=True,feq=True)}
for n,kw in VAR.items():
    for z,m in (("",1.),("_x2",2.)):
        r=day(mult=m,**kw); r.index.name="date"; r.rename("ret").round(8).to_csv(H/f"data/day_{n}{z}.csv"); show(n+z,r)
print("--- neighbours (own step / rounded-share step, both with weighted fades), $13,500 then $25,000")
for eq in (13500,25000):
    for th in (0,.1,.15,.2,.25,.3,.35,.4,.5):
        a,b=day(theta=th,eq=eq),day(theta=th,eq=eq,lab_theta=True); sa,sb=stat(a),stat(b); print(eq,th,sa["cagr"],sa["sh"],"|",sb["cagr"],sb["sh"],"| 23-26",stat(a[a.index.year>2022])["cagr"],stat(b[b.index.year>2022])["cagr"])
for k in (0,.6,.7,.8,.9,1.): print("SPY part x",k,stat(day(spyk=k)))
