"""OKX lending history for the coins borrow.py left out: 5 to 39 days with 14-day funding under -8 bps (borrow.py took 40 and more, which is hindsight).
Same sampling: one 100-hour page every 8 days. One request at a time. "Not lent" coins are written to data/borrow_none.txt."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

import eng as E

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import dl

f = E.P("bn", "f")
q = E.P("bn", "q").rolling(30, min_periods=15).median().shift(1) >= 5e6
m = np.maximum(f.rolling(14, min_periods=11).mean(), f.rolling(3).mean()).shift(1)
n = ((m < -8e-4) & q)["2024-06":].sum()
okx = {x.stem for x in (E.D / "okx_fund").glob("*.parquet")}
none_ = E.D / "borrow_none.txt"
bad = set(none_.read_text().split()) if none_.exists() else set()
L = [c for c in n.sort_values(ascending=False).index if 5 <= n[c] and c in okx and c in E.P("spot", "o") and c not in bad and not (E.D / f"borrow/{c}.parquet").exists()]
t0 = pd.Timestamp("2024-06-01", tz="UTC")
print("coins to ask", len(L), flush=True)
for i, c in enumerate(L):
    w = m.index[(m[c] < -5e-4) & (m.index >= "2024-06")]
    pts = sorted({t0 + pd.Timedelta(days=8 * int((d - t0).days // 8) + 8) for d in w})
    r = []
    try:
        for k, t in enumerate(pts):
            z = dl.js(f"https://www.okx.com/api/v5/finance/savings/lending-rate-history?ccy={c}&limit=100&after={int(t.timestamp() * 1000)}") or {}
            r += [(int(x["ts"]), float(x["lendingRate"])) for x in z.get("data", [])]
            if k == 3 and not r:
                break
    except Exception as e:
        print(i, c, "FAILED", str(e)[:80], flush=True)
        continue
    if not r:
        with none_.open("a") as g:
            g.write(c + "\n")
        print(i, c, "not lent", flush=True)
        continue
    s = pd.DataFrame(r, columns=["t", "lend"]).drop_duplicates("t")
    s.index = pd.to_datetime(s.pop("t"), unit="ms", utc=True)
    s.sort_index().to_parquet(E.D / f"borrow/{c}.tmp")
    (E.D / f"borrow/{c}.tmp").rename(E.D / f"borrow/{c}.parquet")
    print(i, c, len(pts), "pages, lending %/yr", round(s.lend.mean() * 100), "funding", round(f[c][w].mean() * 36500), flush=True)
