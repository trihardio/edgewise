"""Downloads for the carry lab. Free public data, no keys. Resumable: a file that exists is not fetched again.
Usage: dl.py bench|okx_fund|okx_px|okx_lend|deribit|gate_fund|gate_px|recent"""
import gzip
import io
import json
import sys
import threading
import time
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pandas as pd
import requests

HERE = Path(__file__).resolve().parent
D = HERE / "data"
R = HERE.parents[1]
UA = {"User-Agent": "paper-research-reader", "Accept": "*/*"}


LOCAL = threading.local()


def get(url, tries=6, body=None):
    """Bytes, or None when the server says the thing does not exist. One kept-open connection a thread: a new one costs 3-5 s here."""
    err = None
    for k in range(tries):
        try:
            if not hasattr(LOCAL, "s"):
                LOCAL.s = requests.Session()
                LOCAL.s.headers.update(UA)
            r = LOCAL.s.request("POST" if body else "GET", url, json=body, timeout=20)
            if r.status_code in (404, 403, 400):
                return None
            r.raise_for_status()
            return r.content
        except requests.RequestException as e:
            err = e
            time.sleep(.6 * (k + 1) ** 1.5)
    raise RuntimeError(f"{url[:120]}: {err}")


def save(df, f):
    f.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(f)


def js(url, **k):
    b = get(url, **k)
    return None if b is None else json.loads(b)


def liquid(usd=5e6):
    """Coin -> months in which its Binance or Bybit perp traded `usd` a day (30-day median), one month added on each side. Longest first."""
    out = {}
    for v in ("bn", "by"):
        q = pd.read_parquet(D / f"p_{v}_q.parquet")
        m = q.rolling(30, min_periods=15).median().groupby(q.index.strftime("%Y-%m")).max()
        for c in m:
            x = m.index[m[c] >= usd]
            if len(x) and c.isascii():
                for y in x:
                    p = pd.Period(y, "M")
                    out.setdefault(c, set()).update(str(p + k) for k in (-1, 0, 1))
    return dict(sorted(out.items(), key=lambda kv: -len(kv[1])))


def pool(fn0, items, n=4):
    def fn(x):
        try:
            return fn0(x)
        except RuntimeError as e:                                           # this item is fetched by the next run
            return f"FAILED {str(e)[:150]}"
    done = 0
    with ThreadPoolExecutor(n) as ex:
        for r in ex.map(fn, items):
            done += 1
            if r:
                print(done, len(items), r, flush=True)


def bench():
    x = []
    for y in range(2019, 2027):
        b = get("https://home.treasury.gov/resource-center/data-chart-center/interest-rates/daily-treasury-rates.csv/"
                f"{y}/all?type=daily_treasury_bill_rates&field_tdr_date_value={y}&page&_format=csv")
        x.append(pd.read_csv(io.BytesIO(b)))
    x = pd.concat(x)
    s = pd.Series(x["13 WEEKS COUPON EQUIVALENT"].to_numpy(float), index=pd.to_datetime(x["Date"]), name="tbill").sort_index()
    save(s.to_frame(), D / "tbill.parquet")
    print("tbill", s.resample("YE").mean().round(2).to_dict(), flush=True)
    for name, pid in {"susde": "66985a81-9c51-46ca-9977-42b4fe7bc6df", "aave_usdc": "aa70268e-4b52-42bf-a116-608b370f9501",
                      "aave_usdt": "f981a304-bb6c-45b8-b0c5-fd2f515ad23a"}.items():
        d = pd.DataFrame(js(f"https://yields.llama.fi/chart/{pid}")["data"])
        s = pd.Series(d.apyBase.fillna(d.apy).to_numpy(float), index=pd.to_datetime(d.timestamp, utc=True).dt.floor("D"), name=name)
        save(s[~s.index.duplicated()].to_frame(), D / f"{name}.parquet")
        print(name, s.index[0], s.groupby(s.index.year).mean().round(2).to_dict(), flush=True)
    for sym in ("fUSD", "fUST"):
        rows, t = [], 1451606400000
        while True:
            z = js(f"https://api-pub.bitfinex.com/v2/candles/trade:1D:{sym}:a30:p2:p30/hist?limit=1000&sort=1&start={t}")
            rows += z or []
            if not z or len(z) < 1000:
                break
            t = z[-1][0] + 1
            time.sleep(3)
        d = pd.DataFrame(rows, columns=["t", "open", "close", "high", "low", "vol"])
        d.index = pd.to_datetime(d.pop("t"), unit="ms", utc=True)
        save(d, D / f"bfx_{sym}.parquet")
        print(sym, len(d), d.close.groupby(d.index.year).mean().mul(36500).round(1).to_dict(), flush=True)


def okx_fund():
    alive = {x["instFamily"].split("-")[0] for x in js("https://www.okx.com/api/v5/public/instruments?instType=SWAP")["data"] if x["settleCcy"] == "USDT"}
    print(len(alive), "alive", flush=True)

    def one(kv):
        k, ms = kv
        f = D / f"okx_fund/{k}.parquet"
        if f.exists() or f.with_suffix(".none").exists():
            return None
        x, ms = [], sorted(m for m in ms if "2021-10" <= m <= "2026-11")

        def zp(m):
            return get(f"https://static.okx.com/cdn/okex/traderecords/swaprates/monthly/{m.replace('-', '')}/{k}-USDT-SWAP-fundingrates-{m}.zip")
        if k not in alive and not any(zp(ms[i]) for i in {0, len(ms) // 3, 2 * len(ms) // 3, len(ms) - 1} if ms):
            ms = []                                                         # never on OKX, as far as four months across its life show
        for m in ms:
            z = zp(m)
            if z:
                q = zipfile.ZipFile(io.BytesIO(z))
                x.append(pd.read_csv(q.open(q.namelist()[0])))
        if not x:
            f.parent.mkdir(exist_ok=True)
            f.with_suffix(".none").touch()
            return None
        save(pd.concat(x), f)
        return f"{k} {len(x)}m"
    pool(one, list(liquid().items()), 12)


def okx_px():
    names = [f.stem for f in sorted((D / "okx_fund").glob("*.parquet"))]

    def one(k):
        f = D / f"okx_px/{k}.parquet"
        if f.exists():
            return None
        rows, after = [], ""
        while True:
            z = js(f"https://www.okx.com/api/v5/market/history-candles?instId={k}-USDT-SWAP&bar=1Dutc&limit=100{after}")
            z = (z or {}).get("data") or []
            rows += z
            time.sleep(.25)
            if len(z) < 100:
                break
            after = f"&after={z[-1][0]}"
        if not rows:
            return f"{k} no candles (delisted)"
        d = pd.DataFrame(rows).iloc[:, [0, 1, 2, 3, 4, 7]].astype(float)
        d.columns = ["t", "open", "high", "low", "close", "quote_volume"]
        d.index = pd.to_datetime(d.pop("t"), unit="ms", utc=True)
        save(d.sort_index(), f)
    pool(one, names, 3)


def okx_lend():
    def one(c):
        f = D / f"okx_lend_{c}.parquet"
        if f.exists():
            return None
        rows, after = [], ""
        while True:
            z = js(f"https://www.okx.com/api/v5/finance/savings/lending-rate-history?ccy={c}&limit=100{after}")["data"]
            rows += [(int(r["ts"]), float(r["lendingRate"]), float(r["rate"])) for r in z]
            time.sleep(.3)
            if len(z) < 100:
                break
            after = f"&after={z[-1]['ts']}"
        d = pd.DataFrame(rows, columns=["t", "lend", "rate"])
        d.index = pd.to_datetime(d.pop("t"), unit="ms", utc=True)
        save(d.sort_index(), f)
        return f"{c} {len(d)} {d.index.min()} {d.lend.groupby(d.index.year).mean().round(4).to_dict()}"
    pool(one, ["USDT", "USDC"], 2)


def deribit():
    for c in ("BTC-PERPETUAL", "ETH-PERPETUAL"):
        x, t = [], pd.Timestamp("2019-05-01", tz="UTC")
        while t < pd.Timestamp("2026-12-23", tz="UTC"):
            u = t + pd.Timedelta(days=28)
            z = js(f"https://www.deribit.com/api/v2/public/get_funding_rate_history?instrument_name={c}"
                   f"&start_timestamp={int(t.timestamp() * 1000)}&end_timestamp={int(u.timestamp() * 1000)}")
            x += [(r["timestamp"], r["interest_1h"], r["index_price"]) for r in z["result"]]
            t = u
            time.sleep(.25)
        d = pd.DataFrame(x, columns=["t", "rate", "index"]).drop_duplicates("t")
        d.index = pd.to_datetime(d.pop("t"), unit="ms", utc=True)
        save(d, D / f"deribit_{c[:3]}.parquet")
        print(c, len(d), d.rate.groupby(d.index.year).sum().mul(100).round(2).to_dict(), flush=True)


def gate(kind, sub, cols, lo):
    alive = {x["name"].removesuffix("_USDT") for x in js("https://api.gateio.ws/api/v4/futures/usdt/contracts")}

    def one(kv):
        k, ms = kv
        f = D / f"gate_{kind}/{k}.parquet"
        if f.exists() or f.with_suffix(".none").exists():
            return None
        x, ms = [], sorted(m for m in ms if lo <= m <= "2026-11")

        def zp(m):
            return get(f"https://download.gatedata.org/futures_usdt/{sub}/{m.replace('-', '')}/{k}_USDT-{m.replace('-', '')}.csv.gz")
        if k not in alive and not any(zp(ms[i]) for i in {0, len(ms) // 3, 2 * len(ms) // 3, len(ms) - 1} if ms):
            ms = []
        for m in ms:
            z = zp(m)
            if z:
                x.append(pd.read_csv(io.BytesIO(gzip.decompress(z)), header=None, names=cols))
        if not x:
            f.parent.mkdir(exist_ok=True)
            f.with_suffix(".none").touch()
            return None
        save(pd.concat(x), f)
        return f"{k} {len(x)}m"
    pool(one, list(liquid().items()), 12)


if __name__ == "__main__":
    j = sys.argv[1]
    if j == "gate_fund":
        gate("fund", "funding_applies", ["t", "rate"], "2020-10")
    elif j == "gate_px":
        gate("px", "candlesticks_1d", ["t", "vol", "close", "high", "low", "open"], "2020-10")
    else:
        globals()[j]()
