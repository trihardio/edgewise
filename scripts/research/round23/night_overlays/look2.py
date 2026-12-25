import sys; sys.dont_write_bytecode=True
from pathlib import Path
import numpy as np,pandas as pd
R=Path(__file__).resolve().parents[2]; n=pd.read_parquet(R/"round21/etf_flows/data/nav.parquet"); g=n.groupby("s").d.agg(["min","max","size"]); print(len(g)," ".join(g.index)[:900]); print(g.loc[[x for x in ("TWM","SDS","SH","RWM","QID","PSQ","SPXU") if x in g.index]])
sys.path.insert(0,str(R/"round23/review_us_desk"))
from r6 import *
fd,rd,se=pack(); y=yr[rd.e0.values]; print(pd.Series(y[rd.w.values>0]).value_counts().sort_index().to_dict()); print(rd.mc.describe().round(-6).to_dict()); print(rd[["dv20","hsc"]].describe().round(5).to_string())
