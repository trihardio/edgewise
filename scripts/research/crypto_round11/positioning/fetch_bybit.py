"""Round 11 positioning: Bybit v5 public REST, daily open interest and all-accounts buy/sell ratio for linear USDT
perps (live and status=Closed) whose coin was ever in Binance's point-in-time top-100 perp list (2020-02..2026-10).

Endpoints (public, default client identity, at most 8 requests a second):
  /v5/market/instruments-info  category=linear, status=Trading|Closed (cursor pages)
  /v5/market/open-interest     intervalTime=1d, limit 200, paged backwards by endTime (openInterest in coin units)
  /v5/market/account-ratio     period=1d, limit 500, paged backwards by endTime (buyRatio, sellRatio)
Bybit sends refusals as HTTP 200 with retCode != 0: every page is checked; a refusal backs off and retries, and a
symbol that still fails is logged to bybit_failed.jsonl and not saved.
Output: data/cache/round11_positioning/bybit/<SYM>.parquet (index = row timestamp UTC, columns oi, buy, sell).
Usage: fetch_bybit.py run | test
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import pandas as pd
import requests

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
OUT = ROOT / "data" / "cache" / "round11_positioning"
BY = OUT / "bybit"
FAIL = OUT / "bybit_failed.jsonl"
API = "https://api.bybit.com/v5/market"
STOP_MS = int(pd.Timestamp("2026-11-01", tz="UTC").value // 1_000_000)
GAP = 1 / 8
_last = [0.0]


def get(path: str, params: dict) -> dict:
    for k in range(6):
        dt = time.monotonic() - _last[0]
        if dt < GAP:
            time.sleep(GAP - dt)
        _last[0] = time.monotonic()
        try:
            r = requests.get(f"{API}/{path}", params=params, timeout=30)
            j = r.json() if r.status_code == 200 else {"retCode": r.status_code}
        except (requests.RequestException, ValueError):
            j = {"retCode": -1}
        if j.get("retCode") == 0:
            return j["result"]
        time.sleep(2.0 * (k + 1))
    raise RuntimeError(f"refused {path} {params} {j}")


def instruments() -> list[dict]:
    rows = []
    for st in ("Trading", "Closed"):
        cur = ""
        while True:
            res = get("instruments-info", {"category": "linear", "status": st, "limit": 1000, **({"cursor": cur} if cur else {})})
            rows += [x for x in res["list"] if x.get("quoteCoin") == "USDT" and x.get("contractType") == "LinearPerpetual"]
            cur = res.get("nextPageCursor") or ""
            if not cur or not res["list"]:
                break
    return rows


def norm(sym: str) -> str:
    """Coin key shared by both venues: drop a 1000/10000/1000000/1M multiplier at either end and the USDT quote."""
    b = sym[:-4] if sym.endswith("USDT") else sym
    for p in ("1000000", "10000", "1000", "1M"):
        if b.startswith(p) and len(b) > len(p):
            b = b[len(p):]
            break
    for p in ("1000",):
        if b.endswith(p) and len(b) > len(p):
            b = b[: -len(p)]
    return b


def series(path: str, base: dict, lo_ms: int, hi_ms: int, field: str) -> list[dict]:
    out, end = [], hi_ms
    while end > lo_ms:
        L = get(path, dict(base, endTime=end))["list"]
        if not L:
            break
        out += L
        ts = min(int(x["timestamp"]) for x in L)
        if ts >= end:
            break
        end = ts - 1
    return out


def one(ins: dict) -> pd.DataFrame | None:
    s = ins["symbol"]
    lo = int(ins.get("launchTime") or 0)
    hi = min(int(ins.get("deliveryTime") or 0) or STOP_MS, STOP_MS)
    oi = series("open-interest", {"category": "linear", "symbol": s, "intervalTime": "1d", "limit": 200}, lo, hi, "openInterest")
    ra = series("account-ratio", {"category": "linear", "symbol": s, "period": "1d", "limit": 500}, lo, hi, "buyRatio")
    if not oi and not ra:
        return None
    a = pd.Series({int(x["timestamp"]): float(x["openInterest"]) for x in oi}, name="oi", dtype=float)
    b = pd.DataFrame({int(x["timestamp"]): {"buy": float(x["buyRatio"]), "sell": float(x["sellRatio"])} for x in ra}).T
    df = pd.concat([a, b], axis=1) if len(b) else a.to_frame()
    df = df[(df.index >= lo - 86_400_000) & (df.index <= hi)]    # pages overshoot the launch day
    df.index = pd.to_datetime(df.index.astype("int64"), unit="ms", utc=True)
    return df.sort_index()


def main() -> None:
    BY.mkdir(parents=True, exist_ok=True)
    mem = json.loads((ROOT / "data" / "cache" / "binance_vision" / "perp_members_100.json").read_text())
    want = {norm(s) for m, L in mem.items() if m <= "2026-10" for s in L}
    ins = [x for x in instruments() if norm(x["symbol"]) in want]
    (OUT / "bybit_instruments.json").write_text(json.dumps(ins))
    print("bybit usdt perps matched", len(ins), "of coins wanted", len(want), flush=True)
    for i, x in enumerate(ins):
        f = BY / f"{x['symbol']}.parquet"
        if f.exists():
            continue
        try:
            df = one(x)
        except RuntimeError as e:
            with open(FAIL, "a") as fh:
                fh.write(json.dumps({"sym": x["symbol"], "err": str(e)[:300]}) + "\n")
            continue
        if df is not None:
            df.to_parquet(f)
        if i % 25 == 0:
            print(i, x["symbol"], 0 if df is None else len(df), flush=True)
    print("done", flush=True)


if __name__ == "__main__":
    if sys.argv[1] == "test":
        assert norm("1000PEPEUSDT") == norm("PEPEUSDT") == "PEPE" and norm("SHIB1000USDT") == "SHIB" == norm("1000SHIBUSDT")
        assert norm("1INCHUSDT") == "1INCH" and norm("10000NFTUSDT") == "NFT"
        x = {"symbol": "BTCUSDT", "launchTime": str(int(pd.Timestamp("2023-01-01", tz="UTC").value // 10**6)),
             "deliveryTime": str(int(pd.Timestamp("2023-03-01", tz="UTC").value // 10**6))}
        df = one(x)
        assert df.index.min() >= pd.Timestamp("2022-12-31", tz="UTC") and df.index.max() <= pd.Timestamp("2023-03-01", tz="UTC")
        assert df["oi"].notna().sum() >= 55 and df["buy"].between(0, 1).all(), df.describe()
        print("self-test ok", len(df), df.index.min(), df.index.max())
    else:
        main()
