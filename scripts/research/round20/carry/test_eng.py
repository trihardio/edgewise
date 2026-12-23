"""Self-check of the engine on a made-up coin: flat price, 0.1% a day of funding, then a margin blow-up."""
import numpy as np, pandas as pd, eng as E
n=len(E.IDX); one=lambda v: pd.DataFrame({"BTC":np.full(n,float(v)),"XYZ":np.full(n,float(v))},E.IDX)
for v in ("spot","bn"):
    for f in "ohlc": E._c[v,f]=one(10)
    E._c[v,"q"]=one(1e9)
E._c["bn","f"]=one(0).assign(XYZ=.001)
tb=np.full(n,.0001); A=E.pairs([("spot","bn")]); p=E.lay(A,E.simple(["bn"],14))
x,dep,fo=E.run(A,p,tb,"2021-01-01","2021-12-31",slots=1,hold=20,leave=.5)
w=.75; want=w*.001; assert fo==0 and abs(x.iloc[1]-want)<1e-5, (x.iloc[1],want)                       # spot 0.75, margin 0.25, nothing idle
assert abs(x.iloc[0]-(want-w*(1e-3+5e-4+2e-3)))<2e-5, x.iloc[0]                                          # opening day pays one side of all four costs
E._c["bn","h"].loc["2021-06-01","XYZ"]=40; A=E.pairs([("spot","bn")]); y,_,fo=E.run(A,p,tb,"2021-01-01","2021-12-31",slots=1,hold=20,leave=.5)
assert fo==1 and y["2021-06-01"]<-.02, (fo,y["2021-06-01"])                                               # the short at 4x its price: closed by force at a loss
q=E.simple(["bn"],14)["bn"]["XYZ"]; f=E._c["bn","f"]["XYZ"].copy(); f.iloc[900]=9; E._c["bn","f"]["XYZ"]=f; assert E.simple(["bn"],14)["bn"]["XYZ"].iloc[900]==q.iloc[900]   # today's funding is not in today's signal
print("ok")
