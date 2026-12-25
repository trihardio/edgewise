"""Overlooked with careful costs: closing auction at a quarter of the half-spread + 5 bps, the full half-spread when our order is over a quarter of the usual closing auction (6.9% of the daily money) or that is unknown; smallest commissions of 35 cents. acct: the whole account in dollars. -> data/careful.npz"""
import sys; sys.dont_write_bytecode=True
from pathlib import Path
import numpy as np
O=Path(__file__).resolve().parent; P=O.parents[1]/"round22/review_refill"; sys.path.insert(0,str(P))
g={"__name__":"x","__file__":str(P/"overlooked.py")}; exec(compile((P/"overlooked.py").read_text(encoding="utf-8").split("r, v = account(")[0],"ov","exec"),g)
t=g["t"]; HS=t.s.to_numpy(); dv=np.nan_to_num(t.dv20.to_numpy()); ch=g["ch"]|{2015:g["ch"][2016]}; yr=g["yr"]; o={}; allv={y:list(range(72)) for y in range(2015,2027)}; m=yr>=2016
print("dv20 quartiles",np.nanpercentile(t.dv20,[25,50,75]).round(0))
for acct in (1e5,3e5):
    order=.0246*acct*.372/3; big=(order>.25*.069*dv)|(dv<=0); com=415*.35/(acct*.372/3)/252                       # commissions as a share of the overlay's own money, a day
    for c in (1,2):
        g["COST"]=(np.where(big,HS,.25*HS)+.0005)*c; r,v=g["account"](ch,g["S0"]); k=f"{int(acct/1e5)}_{c}"; o["r_"+k],o["v_"+k]=r-com*c,v; x=(r-com*c-g["BILL"]-0)[m]; print(k,"full spread charged on",round(100*big.mean()),"% of releases | plain over bills",round(252e2*x.mean(),1),"hedged",round(252e2*(g["hedge"](r,v)-com*c-g["BILL"])[m].mean(),1))
np.savez(O/"data/careful.npz",**o)
