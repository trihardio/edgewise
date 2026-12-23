"""Every 8-K (all items) and takeover paper of the mapped issuers: cik, second of acceptance, form, items -> data/ekall.parquet"""
import sys; sys.dont_write_bytecode = True
from pathlib import Path
import pandas as pd
from ch import q
ME = Path(__file__).parent; D = ME / "data/ekall"; D.mkdir(exist_ok=True); c = sorted(pd.read_csv(ME / "data/us/cols.csv").cik.astype(int).unique())
for y in range(2015, 2027):
    f = D / f"{y}.parquet"
    if not f.exists():
        x = q(f"select cik, acceptance_time t, form, arrayStringConcat(items,',') it from datasets.sec_edgar_filing_details where form in ('8-K','6-K','425','SC 13D','SC TO-T') and filing_date>='{y}-01-01' and filing_date<'{y + 1}-01-01' and cik in ({','.join(map(str, c))}) order by cik, t")
        x.to_parquet(f); print(y, len(x), x.cik.nunique(), flush=True)
pd.concat([pd.read_parquet(D / f"{y}.parquet") for y in range(2015, 2027)]).to_parquet(ME / "data/ekall.parquet"); print("done")
