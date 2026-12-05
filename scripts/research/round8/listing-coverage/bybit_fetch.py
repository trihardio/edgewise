"""Bybit USDT linear perps launched before 2024-07-01: daily klines (launch - 60 days .. launch + 130 days, never past
the cut) and funding settlements (launch .. launch + 100 days, never past the cut). Every response is cached by net.py.
HARD GUARD: request end times stop at 2024-07-01 00:00 UTC minus 1 ms and every parsed row dated on or after
2024-07-01 is dropped before anything else, then asserted.

  .venv/bin/python -I scripts/research/round8/listing-coverage/bybit_fetch.py
"""
import hashlib
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import net  # noqa: E402
import pandas as pd  # noqa: E402

CUT = pd.Timestamp("2024-07-01", tz="UTC")
CUT_MS = int(CUT.timestamp() * 1000)
OUT = net.ROOT / "data" / "results" / "research" / "round8" / "listing-coverage"
DAY = 86_400_000
K = "https://api.bybit.com/v5/market/kline?category=linear&interval=D&limit=1000"
F = "https://api.bybit.com/v5/market/funding/history?category=linear&limit=200"


def ok_json(url: str, sym: str) -> dict:
    """Bybit's answer with retCode 0. Its rate-limit refusal arrives as HTTP 200 with another retCode and net.py has
    cached it by then: drop that cache entry, wait, ask again (added 2026-12-05 after the first holdout run died here)."""
    j = None
    for wait in (0, 15, 45, 120):
        time.sleep(wait)
        j = net.get_json(url)
        if j and j["retCode"] == 0:
            return j
        (net.CACHE / (hashlib.sha1(url.encode()).hexdigest() + ".bin")).unlink(missing_ok=True)
    raise AssertionError((sym, j and j.get("retMsg")))


def klines(sym: str, launch_ms: int, cut: pd.Timestamp = CUT) -> pd.DataFrame:
    s, e = launch_ms - 60 * DAY, min(launch_ms + 130 * DAY, int(cut.timestamp() * 1000) - 1)
    j = ok_json(f"{K}&symbol={sym}&start={s}&end={e}", sym)
    rows = j["result"]["list"]
    d = pd.DataFrame(rows, columns=["t", "open", "high", "low", "close", "volume", "turnover"]).astype(float)
    d.index = pd.to_datetime(d.pop("t").astype("int64"), unit="ms", utc=True)
    d = d.sort_index()
    d = d[d.index < cut]                              # guard before any use
    assert d.empty or d.index.max() < cut
    return d.rename(columns={"turnover": "quote_volume"})


def funding(sym: str, launch_ms: int, cut: pd.Timestamp = CUT) -> pd.Series:
    s, e = launch_ms - DAY, min(launch_ms + 100 * DAY, int(cut.timestamp() * 1000) - 1)
    out = []
    while e > s:
        j = ok_json(f"{F}&symbol={sym}&startTime={s}&endTime={e}", sym)
        L = j["result"]["list"]
        if not L:
            break
        out += [(int(x["fundingRateTimestamp"]), float(x["fundingRate"])) for x in L]
        oldest = min(int(x["fundingRateTimestamp"]) for x in L)
        if len(L) < 200:
            break
        e = oldest - 1
    if not out:
        return pd.Series(dtype=float)
    r = pd.Series(dict(out)).sort_index()
    r.index = pd.to_datetime(r.index, unit="ms", utc=True)
    r = r[r.index < cut]
    assert r.empty or r.index.max() < cut
    return r


def fetch_all(ins: pd.DataFrame, cut: pd.Timestamp = CUT, launch_from: pd.Timestamp | None = None):
    """Daily bars and funding of every USDT perp launched before `cut` (and on/after `launch_from`)."""
    p = ins[(ins.contractType == "LinearPerpetual") & (ins.quoteCoin == "USDT") & (ins.launchTime < cut)]
    if launch_from is not None:
        p = p[p.launchTime >= launch_from]
    bars, fund, meta = [], [], []
    for n, x in enumerate(p.itertuples()):
        lm = int(x.launchTime.timestamp() * 1000)
        d = klines(x.symbol, lm, cut)
        f = funding(x.symbol, lm, cut)
        if len(d):
            bars.append(d.assign(symbol=x.symbol))
        if len(f):
            fund.append(pd.DataFrame({"rate": f.to_numpy(), "symbol": x.symbol}, index=f.index))
        meta.append({"symbol": x.symbol, "bars": len(d), "funding": len(f)})
        if n % 50 == 0:
            print(n, x.symbol, len(d), len(f), flush=True)
    B = pd.concat(bars)
    B.index.name = "time"
    Fd = pd.concat(fund)
    Fd.index.name = "time"
    assert B.index.max() < cut and Fd.index.max() < cut
    return B, Fd, pd.DataFrame(meta)


def main():
    B, Fd, M = fetch_all(pd.read_parquet(OUT / "bybit_instruments.parquet"))
    B.to_parquet(OUT / "bybit_bars_1d.parquet")
    Fd.to_parquet(OUT / "bybit_funding.parquet")
    M.to_parquet(OUT / "bybit_fetch_meta.parquet")
    print("perps", len(M), "with bars", int((M.bars > 0).sum()), "with funding", int((M.funding > 0).sum()),
          "max bar date", B.index.max(), "max funding date", Fd.index.max())


if __name__ == "__main__":
    main()
