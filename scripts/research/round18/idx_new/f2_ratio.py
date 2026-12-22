"""Exchange monthly 'financial data and ratio' table -> cache/ratio_YYYYMM.parquet. args: first last (YYYY-MM). Design months only until FREEZE."""
import pandas as pd, pathlib, sys
from get import js
for m in pd.period_range(sys.argv[1], sys.argv[2], freq="M"):
    p = pathlib.Path(f"cache/ratio_{m.strftime('%Y%m')}.parquet")
    if p.exists(): continue
    d = js(f"/primary/DigitalStatistic/GetApiDataPaginated?urlName=LINK_FINANCIAL_DATA_RATIO&periodYear={m.year}&periodMonth={m.month}&periodType=monthly&isPrint=False&cumulative=false&pageSize=2000&pageNumber=1&orderBy=&search=")["data"]
    x = pd.DataFrame(d)
    if len(x): x["month"] = str(m); x.astype({c: str for c in x.columns if x[c].dtype == object}).to_parquet(p)
    print(m, len(x), x.fsDate.value_counts().head(3).to_dict() if len(x) else "", flush=True)
