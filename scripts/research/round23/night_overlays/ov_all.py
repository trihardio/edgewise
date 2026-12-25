"""Overlooked Results in other forms: all 72 versions in one purse; hedge forms; no borrowing."""
import sys; sys.dont_write_bytecode=True
from pathlib import Path
import numpy as np
O=Path(__file__).resolve().parent; P=O.parents[1]/"round22/review_refill"; sys.path.insert(0,str(P))
src=(P/"overlooked.py").read_text(encoding="utf-8"); g={"__name__":"x","__file__":str(P/"overlooked.py")}
exec(compile(src.split("r, v = account(")[0],"ov","exec"),g); C0=g["COST"].copy(); o={}; ys=range(2015,2027); all72={y:list(range(len(g["grid"]))) for y in ys}
print(g["grid"][:3],len(g["grid"]),{y:u for y,u in g["ch"].items()})
S0_=g["t"].s.to_numpy(); print("half-spread bps quartiles of picks",(1e4*g["np"].nanpercentile(S0_[g["sc"]>.5],[25,50,75])).round(0))
for c in (1,2,3,4):                # 3 and 4: both legs in the closing auction at a quarter of the half-spread, 1x and 2x costs
    g["COST"]=C0*c if c<3 else (.25*S0_+.0005)*(c-2)
    for n,b in (("five",g["ch"]|{2015:g["ch"][2016]}),("all",all72)): r,v=g["account"](b,g["S0"]); o[f"r_{n}{c}"],o[f"v_{n}{c}"]=r,v; h=g["hedge"](r,v); o[f"h_{n}{c}"]=h; g["show"](f"{n} x{c} hedged",g["pd"].Series(h,g["DAYS"])["2016":]); g["show"](f"{n} x{c} plain",g["pd"].Series(r,g["DAYS"])["2016":]); print("  invested",v[g["yr"]>=2016].mean().round(3))
np.savez(O/"data/ov_all.npz",**o,days=np.array(g["DAYS"].values.astype("datetime64[D]")),bill=np.asarray(g["BILL"]))
