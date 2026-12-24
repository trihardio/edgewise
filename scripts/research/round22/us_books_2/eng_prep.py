"""Leveraged Engine A as it runs (round 19's own code, read-only) -> data/eng.npz: weights of the rolling chain, open and day returns of the funds, the two parts, and the fund-flow scores."""
import sys, os; sys.dont_write_bytecode=True
from pathlib import Path
ME=Path(__file__).resolve().parent; RR=ME.parents[1]; sys.path.insert(0,str(RR/"round19/us_leverage"))
import numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
import final; from final import *; import pickle
w,r,p=chainA(fam); c=pd.read_csv(RR/"round19/us_leverage/returns_leveraged_engine_A.csv",index_col=0,parse_dates=True).ret; x=r["2004":]; print("chain",((1+x).prod()**(252/len(x))-1).round(4),"corr with the file",np.corrcoef(x.reindex(c.index),c)[0,1].round(5)); print({y:n for y,n in p.items() if y in(2004,2008,2009,2015,2026)},{k:sum(v==k for v in p.values()) for k in set(p.values())})
import importlib.util; s=importlib.util.spec_from_file_location("rebuild",RR/"round21/review_etf_flows/rebuild.py"); rb=importlib.util.module_from_spec(s); s.loader.exec_module(rb)
fl,_=rb.flows(); fl=fl.reindex(columns=["index","ndx","spx"]); print("flows",fl.index[0],fl.index[-1])
C=list(w.columns); ix=w.index; f=dict(d=ix.values.astype("datetime64[D]"),cols=np.array(C),W=w.values,ON=lib.ON[C].reindex(ix).fillna(0).values,ID=lib.ID[C].reindex(ix).fillna(0).values,cash=lib.R["cash"].reindex(ix).fillna(0).values,r=r.reindex(ix).values,fl=fl.reindex(ix).values)
for k in("dm","dip"): f["E_"+k]=fam[k].reindex(index=ix,columns=BASE).fillna(0).values
np.savez(ME/"data/eng.npz",**f); pickle.dump(p,open(ME/"data/eng_picks.pkl","wb")); fl.to_parquet(ME/"data/flows.parquet")
