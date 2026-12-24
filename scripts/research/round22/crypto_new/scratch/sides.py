import sys; sys.path.insert(0,str(__import__("pathlib").Path(__file__).resolve().parents[1]))
from f3 import *
from f5 import comp
v=pd.read_parquet(D/"ven1.parquet"); print("listings best", v.sort_values("sh").tail(4)[["rule","cagr","sh"]].to_string()); y=pd.read_csv(HERE/"returns_gate_crowd_strict.csv"); print("csv", y.date.iloc[0], y.date.iloc[-1], len(y), y.ret.isna().sum())
W=sleeves(comp(U,("forced","per_head","fade_crowd")),U,14); t=P.idx>="2024-01-01"; G=(W*P.net)[t]; L_=np.where(W[t]>0,G,0).sum(0); S_=np.where(W[t]<0,G,0).sum(0); o=np.argsort(-G.sum(0))[:10]; print([(P.cols[i],"long",round(100*L_[i],1),"short",round(100*S_[i],1)) for i in o]); print("sum of all", round(100*G.sum(),1), "worst", [(P.cols[i],round(100*G.sum(0)[i],1)) for i in np.argsort(G.sum(0))[:5]])
