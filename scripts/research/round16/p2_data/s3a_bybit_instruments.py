"""Task 3a: every Bybit linear instrument, all statuses (Trading, Closed, PreLaunch, Delivering) -> bybit/instruments.csv.

  .venv/bin/python -I scripts/research/round16/p2_data/s3a_bybit_instruments.py
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as c  # noqa: E402

BASE = "https://api.bybit.com/v5/market/instruments-info?category=linear&limit=1000"


def pages(status: str) -> list[dict]:
    out, cursor = [], ""
    while True:
        raw = c.get(BASE + f"&status={status}" + (f"&cursor={cursor}" if cursor else ""))
        d = json.loads(raw or b"{}")
        if d.get("retCode") != 0:
            raise RuntimeError(f"bybit refused: {str(d)[:200]}")
        res = d["result"]
        out += res["list"]
        cursor = res.get("nextPageCursor") or ""
        if not cursor or not res["list"]:
            return out
        time.sleep(0.2)


def main() -> None:
    rows = []
    for st in ("Trading", "Closed", "PreLaunch", "Delivering"):
        got = pages(st)
        print(st, len(got), flush=True)
        for i in got:
            rows.append({"symbol": i["symbol"], "status": i["status"], "contractType": i.get("contractType"),
                         "baseCoin": i.get("baseCoin"), "quoteCoin": i.get("quoteCoin"),
                         "launchTime": pd.to_datetime(int(i["launchTime"]), unit="ms", utc=True) if i.get("launchTime") else pd.NaT,
                         "deliveryTime": pd.to_datetime(int(i["deliveryTime"]), unit="ms", utc=True) if i.get("deliveryTime") not in (None, "", "0") else pd.NaT,
                         "symbolType": i.get("symbolType", ""), "marketRegion": i.get("marketRegion", ""),
                         "fundingInterval": i.get("fundingInterval")})
    df = pd.DataFrame(rows).drop_duplicates("symbol", keep="first")
    out = c.HERE / "bybit"
    out.mkdir(exist_ok=True)
    df.to_csv(out / "instruments.csv", index=False)
    print(len(df), df.groupby(["status", "contractType"]).size().to_dict(), flush=True)
    print(df.groupby(["status", "symbolType"]).size().to_dict(), flush=True)


if __name__ == "__main__":
    main()
