import pandas as pd; from pathlib import Path
R=Path(__file__).resolve().parents[2]
for p in ("round21/etf_flows/data/ES_marks.parquet","round21/etf_flows/data/NQ_marks.parquet"): d=pd.read_parquet(R/p); print(p,d.shape,d.columns.tolist()[:40]); print(d.head(2).to_string()[:900]); print(d.tail(1).to_string()[:900])
for p in ("r_night_25000.csv","r_night_25000_x2.csv","r_night_100000.csv","r_night_100000_x2.csv"): d=pd.read_csv(R/"round23/nq_shares/data"/p); print(p,d.shape,d.columns.tolist(),d.iloc[0].tolist(),d.iloc[-1].tolist())
