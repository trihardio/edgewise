"""LSE Data downloads of lab nq_shares, one at a time, whole years, skipped when on disk.
Use: fetch.py market tf firstyear SYMBOL[=tag] ...    (e.g. fetch.py us_stocks 5m 2016 QQQ SPY)"""
import os, sys, time
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "src"))
from lemma.data import lse

D = Path(__file__).resolve().parent / "data"
LOG = D / "rows.csv"


def get(market, sym, tf, a, b, dest):
    if dest.exists():
        return print("have", dest.name)
    tmp = dest.with_suffix(".tmp.parquet")
    for _ in range(4):
        try:
            lse.client().download(market, sym, tf, a, b, format="parquet", dest=str(tmp))
            os.replace(tmp, dest)
            d = pd.read_parquet(dest, columns=["time"])
            with open(LOG, "a", encoding="utf-8") as f:
                f.write(f"{dest.name},{len(d)}\n")
            return print(dest.name, len(d), d.time.min(), d.time.max(), flush=True)
        except Exception as e:
            print(dest.name, type(e).__name__, str(e)[:200], flush=True)
            if "No stored data" in str(e) or "404" in str(e):
                return
            time.sleep(20)


if __name__ == "__main__":
    market, tf, y0 = sys.argv[1:4]
    for s in sys.argv[4:]:
        for y in range(int(y0), 2027):
            a = "2016-12-26" if y == 2016 else f"{y}-01-01"
            get(market, s, tf, a, f"{y}-12-31" if y < 2026 else "2026-12-25", D / f"{s}_{tf}_{y}.parquet")
            time.sleep(1.2)
