"""LSE Data (free key of the app): fresh NQ/ES minutes after 11 December 2026 and 5-minute bars of markets round 16 never read.
Use: fetch.py fresh | fetch.py RTY DOW ...   Files already on disk are skipped."""
import os
import sys
import time
from pathlib import Path

import pandas as pd

sys.path.insert(0, "src")
from lemma.data import lse

D = Path(__file__).parent / "data"
SYM = {"NQ": "NASDAQ100", "ES": "SP500", "RTY": "RUSSELL2000", "DOW": "DOW", "GOLD": "GOLD", "CL": "CRUDEOIL",
       "ZN": "US10Y", "ZB": "US30Y", "MNQ": "MICRONASDAQ100", "MES": "MICROSP500"}


def get(tag, tf, a, b, dest):
    if dest.exists():
        return print("have", dest.name)
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_suffix(".tmp.parquet")
    for k in range(4):
        try:
            lse.client().download("futures", SYM[tag], tf, a, b, format="parquet", dest=str(tmp))
            os.replace(tmp, dest)
            d = pd.read_parquet(dest, columns=["time"])
            return print(dest.name, len(d), d.time.min(), d.time.max(), flush=True)
        except Exception as e:
            print(dest.name, type(e).__name__, str(e)[:160], flush=True)
            time.sleep(20)


if sys.argv[1] == "fresh":
    for t in ("NQ", "ES"):
        get(t, "1m", "2026-12-12", "2026-12-23", D / "sealed" / f"{t}_1m_fresh.parquet")
elif sys.argv[1] == "micro":
    for t in ("MNQ", "MES"):
        get(t, "1m", "2025-03-03", "2025-05-30", D / f"{t}_1m_sample.parquet")
else:
    for t in sys.argv[1:]:
        for y in range(2017, 2027):
            get(t, "5m", f"{y}-01-01", f"{y}-12-31" if y < 2026 else "2026-12-23", D / f"{t}_5m_{y}.parquet")
            time.sleep(1.5)
