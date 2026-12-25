"""30-minute bars of nine deep US funds from LSE Data, 2020 to 24 Dec 2026, one file a year, one at a time. Stops at 480,000 rows (the lab's share is 500,000)."""
raise SystemExit("do not rerun: LSE charges the one-minute rows it reads, about 105,000 a fund-year; this overran the shared allowance on 25 Dec 2026")
import os, sys, time
from pathlib import Path
import pandas as pd
H = Path(__file__).resolve().parent; D = H / "data/lse"; sys.path.insert(0, str(H.parents[3] / "src"))
from lemma.data import lse
c = lse.client(); n = sum(len(pd.read_parquet(f, columns=["time"])) for f in D.glob("*.parquet"))
for y in range(2026, 2019, -1):
    for s in "IWM TLT USO XLF XLE EEM SLV HYG FXI".split():
        p = D / f"{s}_30m_{y}.parquet"
        if p.exists() or n > 480_000: continue
        for _ in range(4):
            try:
                t = p.with_suffix(".tmp"); c.download("us_stocks", s, "30m", f"{y}-01-01", f"{y}-12-31" if y < 2026 else "2026-12-25", format="parquet", dest=str(t)); os.replace(t, p); k = len(pd.read_parquet(p, columns=["time"])); n += k; print(p.name, k, n, flush=True); break
            except Exception as e: print(p.name, type(e).__name__, str(e)[:160], flush=True); time.sleep(20)
        time.sleep(1.2)
