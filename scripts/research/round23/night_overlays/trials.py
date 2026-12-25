"""Collects every version tried into trials.csv."""
import csv, re
from pathlib import Path
O=Path(__file__).resolve().parent; rows=[]
for p in sorted((O/"data").glob("port_*.csv")):
    for r in csv.DictReader(p.open(encoding="utf-8")): rows.append((p.stem,r["account"],r["name"],r["small"],r["add"],r["add2"],r["gain"],r["t"]))
for f in ("kept","over","n1","desk15","careful"):
    for l in (O/f"data/{f}.txt").read_text(encoding="utf-8").splitlines():
        if re.match(r"(RD|Session|over|kept|ovn|repweek|night|always|desk lev|fd lev|[13]_[12]) ?",l): rows.append((f,"series",re.sub(r"\s+"," ",l)[:150],"","","","",""))
rows+= [("luck","series",f"shuffled ranking {k}","","","","","") for k in range(20)]
with (O/"trials.csv").open("w",newline="",encoding="utf-8") as h: w=csv.writer(h); w.writerow("step account version small_margin added_1x added_2x tested_gain t".split()); w.writerows(rows)
print(len(rows), len({(r[0],r[2],r[3]) for r in rows}))
