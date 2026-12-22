"""dl.py starts funding 10 days before the first liquid day of a window, which leaves 1 to 3 March 2025 empty for coins that were already liquid. Fill it."""
import json
import dl
import pandas as pd
A, n = pd.Timestamp("2025-03-01", tz="UTC"), 0
for f in sorted((dl.D / "hl_fund_sealed").glob("*.parquet")):
    x = pd.read_parquet(f)
    if not (dl.D / "hl_fund_design" / f.name).exists() or x.index[0] <= A + pd.Timedelta(hours=1):
        continue
    end, cur, rows = int(x.index[0].timestamp() * 1000) - 1, int(A.timestamp() * 1000), []
    while cur < end:
        q = json.loads(dl.get(dl.HL, 2.7, dict(type="fundingHistory", coin=f.stem, startTime=cur, endTime=end)) or b"[]")
        n += 1
        rows += [(z["time"], float(z["fundingRate"])) for z in q]
        if len(q) < 500:
            break
        cur = q[-1]["time"] + 1
    if rows:
        y = pd.concat([pd.DataFrame({"rate": [r for _, r in rows]}, dl.ts([t for t, _ in rows]).floor("min")), x])
        y[~y.index.duplicated()].sort_index().to_parquet(f)
print("calls", n)
