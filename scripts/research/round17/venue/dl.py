"""Paced downloads for the venue lab. One thread a venue, resumable. Usage: dl.py bybit_fund|bybit_1h|binance_dated|binance_usdc|bybit_usdc|hl [args]"""
import io
import json
import re
import sys
import time
import urllib.error
import urllib.request
import zipfile
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
P2 = HERE.parents[1] / "round16/p2_data"
D = HERE / "data"
UA = {"User-Agent": "research-script/1.0", "Content-Type": "application/json"}
END = pd.Timestamp("2026-12-01", tz="UTC")
last = {}


def get(url, gap, body=None):
    host = url.split('/')[2]
    for k in range(6):
        time.sleep(max(0, last.get(host, 0) + gap - time.time()))
        last[host] = time.time()
        try:
            return urllib.request.urlopen(urllib.request.Request(url, data=body and json.dumps(body).encode(), headers=UA), timeout=40).read()
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            if e.code in (403, 451, 418):
                raise SystemExit(f"refused {e.code} {url}")                       # a refusal is not worked around
            time.sleep(15 * (k + 1))
        except (OSError, TimeoutError):
            time.sleep(10 * (k + 1))
    raise SystemExit(f"gave up {url}")


def save(df, f):
    f.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(f)


def ts(ms):
    return pd.DatetimeIndex(pd.to_datetime(pd.Series(ms, dtype="int64"), unit="ms", utc=True)).as_unit("us")


def bybit(path):
    for k in range(8):
        d = json.loads(get("https://api.bybit.com/v5/market/" + path, .21) or b"{}")
        if d.get("retCode") == 0:
            return d["result"]["list"]
        if d.get("retCode") not in (10006, 10016, 10018):
            print("bybit says", str(d)[:120], flush=True)
            return []
        time.sleep(5 * (k + 1))
    return []


def bybit_fund(sym, out, cat="linear"):
    f, rows, cur = out / f"{sym}.parquet", [], int(END.timestamp() * 1000) - 1
    if f.exists():
        return
    while True:
        x = bybit(f"funding/history?category={cat}&symbol={sym}&endTime={cur}&limit=200")
        rows += [(int(q["fundingRateTimestamp"]), float(q["fundingRate"])) for q in x]
        if len(x) < 200:
            break
        cur = min(int(q["fundingRateTimestamp"]) for q in x) - 1
    if rows:
        d = pd.DataFrame(rows, columns=["t", "rate"]).drop_duplicates("t").sort_values("t")
        save(pd.DataFrame({"rate": d.rate.to_numpy()}, ts(d.t)), f)


def born():
    x = pd.read_csv(P2 / "bybit/instruments.csv")
    f = lambda c: pd.to_datetime(x[c], utc=True, format="ISO8601").astype("datetime64[ms, UTC]")  # noqa: E731
    return {s: (a, b) for s, a, b in zip(x.symbol, f("launchTime"), f("deliveryTime"))}


def bybit_k(sym, out, iv="60", cat="linear", end=None):
    f, rows, cur = out / f"{sym}.parquet", [], end or int(END.timestamp() * 1000) - 1
    if f.exists():
        return
    a, b = born().get(sym, (pd.NaT, pd.NaT))
    lo = int(a.timestamp() * 1000) if a == a else int(pd.Timestamp("2019-10-01").timestamp() * 1000)
    if b == b:
        cur = min(cur, int(b.timestamp() * 1000))
    step = 1000 * (86400000 if iv == "D" else int(iv) * 60000)
    while cur > lo:                                                                  # the API looks 1,000 bars back from `end` and no further, so a short page is not the last
        x = bybit(f"kline?category={cat}&symbol={sym}&interval={iv}&end={cur}&limit=1000")
        rows += x
        cur = int(x[-1][0]) - 1 if len(x) == 1000 else cur - step
    if rows:
        d = pd.DataFrame(rows).iloc[:, :7].apply(pd.to_numeric)
        d.columns = "t open high low close volume quote_volume".split()
        d = d.drop_duplicates("t").sort_values("t")
        save(d.drop(columns="t").set_axis(ts(d.t)), f)


S3 = "https://s3-ap-northeast-1.amazonaws.com/data.binance.vision"


def keys(prefix):
    out, m = [], ""
    while True:
        x = get(f"{S3}?prefix={prefix}&max-keys=1000&marker={m}", .21).decode()
        k = re.findall(r"<Key>([^<]+)</Key>", x)
        out += k
        if "<IsTruncated>true" not in x:
            return [q for q in out if q.endswith(".zip")]
        m = k[-1]


def zips(ks, cols):
    fr = []
    for k in ks:
        raw = get("https://data.binance.vision/" + k, .21)
        if not raw:
            continue
        z = zipfile.ZipFile(io.BytesIO(raw))
        d = pd.read_csv(z.open(z.namelist()[0]), header=None, low_memory=False)
        if not str(d.iloc[0, 0]).isdigit():
            d = d.iloc[1:]
        fr.append(d.iloc[:, list(cols)].apply(pd.to_numeric).set_axis(list(cols.values()), axis=1))
    if not fr:
        return None
    d = pd.concat(fr).drop_duplicates("t").sort_values("t")
    return d.drop(columns="t").set_axis(ts(d.t))


KL = {0: "t", 1: "open", 2: "high", 3: "low", 4: "close", 5: "volume", 7: "quote_volume"}


def bn_k(mk, sym, out, monthly_only=False):
    f = out / f"{sym}.parquet"
    if f.exists():
        return
    ms = [k for k in keys(f"data/futures/{mk}/monthly/klines/{sym}/1h/")]
    have = {re.search(r"(\d{4}-\d{2})\.zip", k)[1] for k in ms}
    ds = [] if monthly_only else [k for k in keys(f"data/futures/{mk}/daily/klines/{sym}/1h/") if re.search(r"(\d{4}-\d{2})-\d{2}\.zip", k)[1] not in have and "2026-12" not in k]
    d = zips(ms + ds, KL)
    if d is not None:
        save(d, f)


def bn_f(mk, sym, out):
    f = out / f"{sym}.parquet"
    if not f.exists():
        d = zips(keys(f"data/futures/{mk}/monthly/fundingRate/{sym}/"), {0: "t", 2: "rate"})
        if d is not None:
            save(d.set_axis(d.index.floor("min")), f)


def folders(mk):
    out, m = [], ""
    p = f"data/futures/{mk}/monthly/klines/"
    while True:
        x = get(f"{S3}?delimiter=/&prefix={p}&max-keys=1000&marker={m}", .21).decode()
        k = re.findall(rf"<Prefix>{p}([^<]+)/</Prefix>", x)
        out += k
        if "<IsTruncated>true" not in x:
            return out
        m = p + k[-1] + "/"


def coins(n, a="2020-01", b="2027-01"):
    """Binance symbols ever ranked n or better in [a, b) and listed on Bybit too, best rank first."""
    r = pd.read_parquet(P2 / "pit_rank.parquet")
    u = pd.read_csv(P2 / "universe.csv")
    ok = set(u[(u.exchange == "binance") & u.listed_on_both & ~u.not_a_coin].symbol)
    r = r[(r.exchange == "binance") & (r["rank"] <= n) & (r.month >= a) & (r.month < b) & r.symbol.isin(ok)]
    return list(r.groupby("symbol")["rank"].min().sort_values().index)


def bybit_name(s):
    r = pd.read_csv(P2 / "bybit/renamed.csv")
    inst = set(pd.read_csv(P2 / "bybit/instruments.csv").symbol)
    b = re.sub(r"^1(0{3,8}|M)|USDT$", "", s)
    return next((q for q in (s, b + "USDT", "1000" + b + "USDT", b + "1000USDT", "10000" + b + "USDT", "1000000" + b + "USDT") if q in inst), None) or \
        next((x[0] for x in r.itertuples(index=False) if s in x), None)


HL = "https://api.hyperliquid.xyz/info"


def hl(coin, a, b, tag):
    """Hyperliquid daily candles (from the first traded day) and hourly funding in [a, b). 20 calls a minute at most."""
    f = D / f"hl_fund{tag}" / f"{coin}.parquet"
    if f.exists() or (D / f"hl_1d{tag}" / f"{coin}.parquet").exists():
        return
    A, B = (int(pd.Timestamp(x, tz="UTC").timestamp() * 1000) for x in (a, b))
    c = json.loads(get(HL, 3, dict(type="candleSnapshot", req=dict(coin=coin, interval="1d", startTime=A, endTime=B - 1))) or b"[]")
    c = [q for q in c if float(q["v"]) > 0 and q["t"] < B]
    if not c:
        return
    k = pd.DataFrame([[float(q[z]) for z in "ohlcv"] for q in c], columns="open high low close volume".split(), index=ts([q["t"] for q in c]))
    liq = (k.volume * k.close).rolling(30, min_periods=14).median() >= 2e6             # funding is only needed from 10 days before the book is first liquid enough
    if not liq.any():
        save(k, D / f"hl_1d{tag}" / f"{coin}.parquet")
        return
    rows, cur = [], int((liq.idxmax() - pd.Timedelta(days=10)).timestamp() * 1000)
    while cur < B:
        x = json.loads(get(HL, 2.7, dict(type="fundingHistory", coin=coin, startTime=cur, endTime=B - 1)) or b"[]")
        rows += [(q["time"], float(q["fundingRate"])) for q in x]
        if len(x) < 500:
            break
        cur = x[-1]["time"] + 1
    if rows:                                                                         # both files together, so a cut download is started again
        save(k, D / f"hl_1d{tag}" / f"{coin}.parquet")
        save(pd.DataFrame({"rate": [r for _, r in rows]}, ts([t for t, _ in rows]).floor("min")), f)


def main(job, *a):
    if job in ("bybit_fund", "bybit_1h", "bybit_1d"):
        cs = coins(int(a[0]), *a[1:3])
        for i, s in enumerate(cs):
            b = bybit_name(s)
            if b:
                bybit_fund(b, D / job) if job == "bybit_fund" else bybit_k(b, D / job, "D" if job == "bybit_1d" else "60")
            if i % 25 == 0:
                print(i, len(cs), s, b, flush=True)
    if job == "binance_dated":
        for mk in ("cm", "um"):
            for s in [q for q in folders(mk) if re.search(r"_\d{6}$", q) and "BUSD" not in q]:
                bn_k(mk, s, D / f"dated_{mk}")
            print(mk, "done", flush=True)
        for s in "BTC ETH BNB XRP ADA LINK BCH DOT LTC SOL".split():
            bn_k("cm", s + "USD_PERP", D / "cm_perp_1h", True)
            bn_f("cm", s + "USD_PERP", D / "cm_perp_fund")
    if job == "binance_usdc":
        for s in [q for q in folders("um") if q.endswith("USDC")]:
            bn_k("um", s, D / "bn_usdc_1h", True)
            bn_f("um", s, D / "bn_usdc_fund")
    if job == "bybit_usdc":
        x = []
        for st in ("Trading", "Closed"):
            x += [q for q in bybit(f"instruments-info?category=linear&status={st}&limit=1000") if q["contractType"] == "LinearPerpetual" and q["settleCoin"] == "USDC"]
        pd.DataFrame(x)[["symbol", "status", "launchTime"]].to_csv(D / "bybit_usdc.csv", index=False)
        for q in x:
            bybit_fund(q["symbol"], D / "bybit_usdc_fund")
            bybit_k(q["symbol"], D / "bybit_usdc_1h")
    if job == "bybit_dated":
        for cat in ("inverse", "linear"):
            for st in ("Closed", "Trading"):
                for q in [q for c in ("BTC", "ETH") for q in bybit(f"instruments-info?category={cat}&status={st}&baseCoin={c}&limit=1000")]:
                    e = pd.Timestamp(int(q["deliveryTime"] or 0), unit="ms")
                    if "Futures" in q["contractType"] and e.month in (3, 6, 9, 12) and e.dayofweek == 4 and (e + pd.Timedelta(days=7)).month != e.month:
                        bybit_k(q["symbol"], D / "bybit_dated", cat=cat, end=min(int(q["deliveryTime"]), int(END.timestamp() * 1000)) - 1)
    if job == "hl":                                                                 # hl N from to tag: coins ranked N or better in the window
        m = {q["name"] for q in json.loads(get(HL, 3, {"type": "meta"}))["universe"]}
        for i, sym in enumerate(coins(int(a[0]), "2020-01", a[2][:7])):              # ever that rank up to the window end, so no coin is dropped for fading later
            b = sym.removesuffix("USDT")
            b = "k" + b[4:] if b.startswith("1000") else b
            if b in m:
                hl(b, a[1], a[2], a[3])
            if i % 10 == 0:
                print("hl", i, sym, flush=True)
    print("END", job, flush=True)


if __name__ == "__main__":
    # one process, one thread a venue: "job args , job args / job args , ..." with / between venues
    from threading import Thread
    chains = [[j.split() for j in c.split(",")] for c in " ".join(sys.argv[1:]).split("/")]
    th = [Thread(target=lambda c=c: [main(*j) for j in c]) for c in chains]
    [t.start() for t in th]
    [t.join() for t in th]
