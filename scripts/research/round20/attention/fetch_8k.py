"""Results announcements: every 8-K with item 2.02 (and any other 8-K with its items) of the mapped issuers, with the second EDGAR accepted it -> data/ek.parquet"""
import sys; sys.dont_write_bytecode = True
from pathlib import Path
import pandas as pd
from ch import q
ME = Path(__file__).parent; D = ME / "data/ek"; D.mkdir(exist_ok=True); c = sorted(pd.read_csv(ME / "data/us/cols.csv").cik.astype(int).unique()); print(len(c))
for y in range(2014, 2027):
    f = D / f"{y}.parquet"
    if not f.exists(): x = q(f"select cik, acceptance_time t, report_date rd, arrayStringConcat(items,',') it from datasets.sec_edgar_filing_details where form='8-K' and has(items,'2.02') and filing_date>='{y}-01-01' and filing_date<'{y + 1}-01-01' and cik in ({','.join(map(str, c))}) order by cik, t"); x.to_parquet(f); print(y, len(x), x.cik.nunique(), flush=True)
a = pd.concat([pd.read_parquet(D / f"{y}.parquet") for y in range(2014, 2027)]); a.to_parquet(ME / "data/ek.parquet"); print(len(a), a.t.dt.hour.value_counts(normalize=True).round(2).head(8).to_dict())
