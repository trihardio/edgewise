import pandas as pd, json
p=pd.read_parquet("data/cache/filing_drift/past.parquet"); print(p.shape); print(p.dtypes.to_string()[:900]); print(p.tail(3).T.to_string()[:1500])
s=json.load(open("data/cache/filing_drift/state.json")); print({k:(type(v).__name__,len(v) if hasattr(v,"__len__") else v) for k,v in s.items()})
