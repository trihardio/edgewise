"""Candidates over bills, by year, their link with the US account."""
import sys; sys.dont_write_bytecode=True
from pathlib import Path
import numpy as np, pandas as pd
H=Path(__file__).resolve().parent; R=H.parents[1]; sys.path.insert(0,str(R/"round22/portfolio"))
b=pd.read_csv(H.parents[3]/"data/cache/learn/fundamentals/fred-DTB3.csv"); b=pd.Series(pd.to_numeric(b.iloc[:,1],errors="coerce").values,pd.to_datetime(b.iloc[:,0])).dropna()/100
C=dict(echo="round22/review_ndx_earnings/returns_echo_rebuild.csv",echohalf="round22/review_ndx_earnings/returns_echo_rebuild_half_minute.csv",repweek="round22/review_refill/returns_report_week_hedged_one_account.csv",overl="round22/review_refill/returns_overlooked_results_hedged_one_account.csv",ovn="round22/review_ndx_stocks_in_play/returns_overnight_auction_pairs_corrected.csv",snap="round20/us_arb/returns_snapback_shield.csv",winter="round20/us_arb/returns_winter_shield.csv",engine="round22/review_refill/returns_engine_a_one_account.csv")
def rd(p):
    d=pd.read_csv(R/p); return pd.Series(d.iloc[:,1].to_numpy(float),pd.to_datetime(d.iloc[:,0],utc=True).dt.tz_localize(None).dt.normalize()).dropna()
U=pd.read_parquet(R/"round23/portfolio/data/us.parquet"); S={k:rd(v) for k,v in C.items()}
for k,s in S.items():
    s=s[s!=0] if k=="x" else s; bl=b.reindex(s.index,method="ffill")/252; e=(s-bl)["2016":]; y=e.groupby(e.index.year).sum()*100; d=U.desk_new_1.reindex(e.index); en=S["engine"].reindex(e.index)
    w=pd.DataFrame(dict(e=e,d=d,n=en)).rolling(5).sum()["2016":]
    print(k,str(s.index[0])[:10],str(s.index[-1])[:10],"over bills/y",round(100*e.mean()*252,1),"since22",round(100*e["2022":].mean()*252,1),"sr",round(e.mean()/e.std()*252**.5,2),"min day",round(100*e.min(),1),"corr wk desk/engine",round(w.e.corr(w.d),2),round(w.e.corr(w.n),2)); print("   ",y.round(0).astype(int).tolist())
print(pd.read_parquet(R/"round23/portfolio/data/us_use.parquet").describe().round(3).to_string())
import json; print(json.dumps(json.load(open(R/"round23/portfolio/accounts.json")))[:900])
