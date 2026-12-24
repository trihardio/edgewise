import pandas as pd,os,glob,json
r="data/cache/"
for n in ("days","funding"):
    d=pd.read_parquet(r+f"miner_all/{n}.parquet");print(n,d.shape);print(d.iloc[:2,:12].to_string());print(d.iloc[-2:,:8].to_string())
print(glob.glob("scripts/research/round17/data/*")[:30])
c=pd.read_csv("scripts/research/round20/statarb/data/coins.csv");print(c.shape);print(c.head(4).to_string());print(c.iloc[:,1].value_counts().head(12))
x=pd.read_csv("scripts/research/round21/calm_coins/returns_calm_in_bulls.csv");print(x.head(3).to_string(),x.tail(2).to_string(),len(x))
import pyarrow.parquet as q
E=[]
for f in glob.glob(r+"binance_vision/perp_1h/*"):
    t=pd.read_parquet(f,columns=["time"]).time; E.append((os.path.basename(f)[:-8],t.min(),t.max(),len(t)))
E=pd.DataFrame(E,columns=["s","a","b","n"]);E.to_csv("scripts/research/round21/review_calm_coins/data/span.csv");print(E.b.dt.strftime("%Y-%m").value_counts().sort_index().to_string());print(E.a.dt.year.value_counts().sort_index())
