"""Which books of the 'hedged' list are really long against short: exposure to bitcoin, the S&P and the average coin, 5-day blocks, 2021 to November 2026."""
from pathlib import Path
import pandas as pd, numpy as np
H=Path(__file__).resolve().parent; R=H.parents[1]
z=pd.read_parquet(R/"round18/portfolio/cache/listing.parquet"); y=z.loc["2022":"2026-11-30"]
print("listing1 cache columns",list(z.columns)); print("1x",round((1+y.ret).prod()**(365/len(y))-1,4),"2x",round((1+y.ret2).prod()**(365/len(y))-1,4)); print(y[["gross","long","risk"]].groupby(y.index.year).agg(["mean","max"]).round(3).to_string())
F=pd.read_parquet(R/"round22/green_days/data/F.parquet"); print(F.columns.tolist())
P=pd.read_parquet(H/"data/P1.parquet"); use=[c for c in ("btc","spy","alt","alts","iwm") if c in F]
for h in "fasth flow1 flow2 flowv shared picker lean leanv leanokx six miner teamexit kick paper unlock listing1 listing2 upgrade prize venue reopen drain bounce wshield sshield asone calmbull tcarry crowd idx9".split():
    s=P[h].dropna()["2021":"2026-11-30"]; x=pd.concat([s]+[F[c] for c in use],axis=1).dropna().rolling(5).sum().iloc[4::5]
    b=np.linalg.lstsq(np.column_stack([np.ones(len(x)),x.iloc[:,1:]]),x.iloc[:,0],rcond=None)[0]; print(h,len(x),"corr",x.corr().iloc[0,1:].round(2).tolist(),"beta",b[1:].round(3).tolist())
