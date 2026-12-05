"""Bybit linear instruments (Trading + Closed, every page), cached raw, saved as one table. Metadata only: symbol,
baseCoin, quoteCoin, contractType, status, launchTime, deliveryTime, symbolType, isPreListing, fundingInterval.

  .venv/bin/python -I scripts/research/round8/listing-coverage/bybit_instruments.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import net  # noqa: E402
import pandas as pd  # noqa: E402

OUT = net.ROOT / "data" / "results" / "research" / "round8" / "listing-coverage"
BASE = "https://api.bybit.com/v5/market/instruments-info?category=linear&limit=1000"
KEEP = ["symbol", "baseCoin", "quoteCoin", "contractType", "status", "launchTime", "deliveryTime", "symbolType",
        "isPreListing", "fundingInterval"]


def fetch() -> pd.DataFrame:
    rows = []
    for st in ("Trading", "Closed"):
        cur = ""
        while True:
            u = f"{BASE}&status={st}" + (f"&cursor={cur}" if cur else "")
            j = net.get_json(u)
            assert j and j["retCode"] == 0, (st, j and j.get("retMsg"))
            r = j["result"]
            rows += [{k: x.get(k) for k in KEEP} | {"q_status": st} for x in r["list"]]
            cur = r.get("nextPageCursor") or ""
            if not cur:
                break
    d = pd.DataFrame(rows).drop_duplicates("symbol", keep="first")
    for c in ("launchTime", "deliveryTime"):
        d[c] = pd.to_datetime(d[c].astype("int64"), unit="ms", utc=True)
    return d


if __name__ == "__main__":
    d = fetch()
    d.to_parquet(OUT / "bybit_instruments.parquet")
    p = d[(d.contractType == "LinearPerpetual") & (d.quoteCoin == "USDT")]
    print("rows", len(d), "USDT perps", len(p), "by status", p.status.value_counts().to_dict())
