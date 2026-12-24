import pandas as pd
v = pd.read_parquet("data/sp_events.parquet"); print(v.columns.tolist(), len(v)); print(v.head(3).to_string()); print(v.groupby([v.side, "ix"]).size().to_dict())
w = pd.read_parquet("data/sp_win.parquet"); print(w.columns.tolist())
