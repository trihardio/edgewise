"""Overlooked Results as one account (round 22's reviewer), plus the share of money in stocks each evening. Also at double costs. Nothing is written into round 22."""
import sys; sys.dont_write_bytecode=True
from pathlib import Path
import numpy as np
O=Path(__file__).resolve().parent; P=O.parents[1]/"round22/review_refill"; sys.path.insert(0,str(P))
src=(P/"overlooked.py").read_text(encoding="utf-8"); g={"__name__":"x","__file__":str(P/"overlooked.py")}
exec(compile(src.replace("    save(f, s(n))","    pass"),"ov","exec"),g); r1,v1,x1=g["r"],g["v"],g["x"]
g["COST"]=g["COST"]*2; r2,v2=g["account"](g["ch"]|{2015:g["ch"][2016]},g["S0"]); x2=g["hedge"](r2,v2)
np.savez(O/"data/overlooked.npz",r=r1,v=v1,h=x1,r2=r2,h2=x2,days=np.array(g["DAYS"].values.astype("datetime64[D]"))); y=g["yr"]; print("invested mean/max",v1[y>=2016].mean().round(3),v1.max().round(3)); print([round(100*v1[y==k].mean()) for k in range(2016,2027)]); g["show"]("2x hedged",g["pd"].Series(x2,g["DAYS"])["2016":])
