"""Second fetcher, one request at a time, resumes. Jobs: okx (all live OKX USDT swaps round 20 did not ask for: three ratios), gstat (Gate contract statistics for perps
round 20 did not ask for), gfund (Gate funding, monthly archive + last 180 days), mfund (MEXC funding), kfund (KuCoin funding), m1 (1-minute bars of Binance and Bybit
around the events of ev_pick.py). Usage: fetch2.py job job ..."""
import gzip, io, json, sys, time, urllib.parse
from pathlib import Path
import pandas as pd, requests
from fetch_px import D, END, CD, S, js
R20 = CD.parents[1] / "insider_crypto/data"
J = lambda k: (lambda j: j if isinstance(j, list) else j["data"])(json.loads((D / f"lists/{k}.json").read_text()))


def store(x, f):
    if x is None or not len(x): f.with_suffix(".none").touch(); return 0
    x.to_parquet(f.parent / "tmp"); (f.parent / "tmp").rename(f); return 1


def loop(name, L, one):
    O = D / name; O.mkdir(exist_ok=True); n = 0; t0 = time.time()
    for i, c in enumerate(L):
        f = O / f"{c}.parquet"
        if f.exists() or f.with_suffix(".none").exists(): continue
        try: n += store(one(c), f)
        except (RuntimeError, OSError) as e: print("FAILED", c, str(e)[:120], flush=True)
        if i % 50 == 0: print(name, i, len(L), n, round(time.time() - t0), "s", flush=True)
    print(name, "done", len(L), n, flush=True)


def liquid(v, usd):
    out = {}
    for p in (D / f"px_{v}").glob("*.parquet"):
        x = pd.read_parquet(p, columns=["t", "q"]); m = x.q.rolling(30, min_periods=15).median()
        if (m >= usd).any(): i = x.t[m >= usd]; out[p.stem] = (max(x.t.min(), i.min() - 45 * 86400), min(x.t.max(), i.max() + 90 * 86400))   # 45 days before the first liquid day, 90 after the last
    return out


def okx():
    have = {p.stem for p in (R20 / "okx").glob("*.*")}
    L = sorted({x["instId"].split("-")[0] for x in J("okx") if x["instId"].endswith("-USDT-SWAP")} - have)
    F = pd.read_parquet(CD / "p_bn_q.parquet")
    v = F["2024-03":].rolling(30, min_periods=15).median().max(); L = sorted((c for c in L if v.get(c, 0) > 1e6), key=lambda c: -v[c]); print("OKX coins to ask", len(L), flush=True)   # coins Binance also trades, most traded first

    def one(c):
        rows = []
        for e, n in (("long-short-position-ratio-contract-top-trader", "ttp"), ("long-short-account-ratio-contract-top-trader", "tta"), ("long-short-account-ratio-contract", "ls")):
            end = ""
            while True:
                j = js(f"https://www.okx.com/api/v5/rubik/stat/contracts/{e}?instId={urllib.parse.quote(c)}-USDT-SWAP&period=1Dutc&limit=100{end}"); time.sleep(.41)
                r = (j or {}).get("data") or []
                rows += [(n, int(x[0]), float(x[1])) for x in r]
                if len(r) < 100: break
                end = f"&end={r[-1][0]}"
            if not rows: return None
        x = pd.DataFrame(rows, columns=["col", "t", "v"]); x["t"] = pd.to_datetime(x.t, unit="ms"); return x
    loop("okx", L, one)


def gstat():
    have = {p.stem for p in (R20 / "gate").glob("*.parquet")}
    K = ["top_lsr_size", "top_lsr_account", "lsr_account", "long_users", "short_users", "open_interest_usd", "long_liq_usd", "short_liq_usd"]

    def one(c):
        r = js(f"https://api.gateio.ws/api/v4/futures/usdt/contract_stats?contract={urllib.parse.quote(c)}_USDT&interval=1d&limit=2000"); time.sleep(.25)
        if not isinstance(r, list) or not r: return None
        x = pd.DataFrame(r).reindex(columns=["time", *K]).astype(float); x["t"] = pd.to_datetime(x.pop("time"), unit="s"); return x
    loop("gstat", sorted(set(liquid("gate", 1e6)) - have), one)


def gfund():
    L = liquid("gate", 5e6)

    def one(c):
        out = []
        for m in pd.period_range(max(pd.Timestamp(L[c][0], unit="s"), pd.Timestamp("2021-01-01")), min(pd.Timestamp("2026-11-30"), pd.Timestamp(L[c][1], unit="s")), freq="M"):
            r = S.get(f"https://download.gatedata.org/futures_usdt/funding_applies/{m.strftime("%Y%m")}/{c}_USDT-{m.strftime("%Y%m")}.csv.gz", timeout=30)
            if r.status_code == 200: out.append(pd.read_csv(io.BytesIO(gzip.decompress(r.content)), header=None, names=["t", "r"]))
            elif r.status_code not in (403, 404): raise RuntimeError(r.status_code)
            time.sleep(.03)
        t = 1780272000                                                                    # 1 June 2026 on, in case an archive month is missing
        while t < min(END, L[c][1] + 86400):
            j = js(f"https://api.gateio.ws/api/v4/futures/usdt/funding_rate?contract={c}_USDT&from={max(t, int(time.time()) - 179 * 86400)}&to={t + 40 * 86400}&limit=1000"); time.sleep(.1)
            if j: out.append(pd.DataFrame(j)[["t", "r"]].astype(float))
            t += 40 * 86400
        return pd.concat(out).astype(float).drop_duplicates("t").sort_values("t") if out else None
    loop("fund_gate", sorted(L), one)


def mfund():
    def one(c):
        out, p = [], 1
        while True:
            j = js(f"https://contract.mexc.com/api/v1/contract/funding_rate/history?symbol={c}_USDT&page_num={p}&page_size=1000"); time.sleep(.2)
            r = ((j or {}).get("data") or {}).get("resultList") or []
            out += [(x["settleTime"] / 1000, x["fundingRate"]) for x in r]; p += 1
            if len(r) < 1000: break
        return pd.DataFrame(out, columns=["t", "r"]).astype(float).drop_duplicates("t").sort_values("t") if out else None
    loop("fund_mexc", sorted(liquid("mexc", 5e6)), one)


def kfund():
    L = liquid("kucoin", 5e6)

    def one(c):
        out, t = [], int(L[c][0])
        while t < min(END, L[c][1] + 86400):
            step = 30
            while True:
                j = js(f"https://api-futures.kucoin.com/api/v1/contract/funding-rates?symbol={'XBT' if c == 'BTC' else c}USDTM&from={t * 1000}&to={(t + step * 86400) * 1000}"); time.sleep(.12)
                r = (j or {}).get("data") or []
                if len(r) < 100 or step <= 2: break
                step //= 2
            out += [(x["timepoint"] / 1000, x["fundingRate"]) for x in r]; t += step * 86400
        return pd.DataFrame(out, columns=["t", "r"]).astype(float).drop_duplicates("t").sort_values("t") if out else None
    loop("fund_kucoin", sorted(L), one)


def m1():
    E = pd.read_parquet(D / "events.parquet").sort_values("move", ascending=False)
    byn = {p.stem for p in (CD.parents[2] / "round17/venue/data/bybit_1d").glob("*.parquet")}
    items = {}
    for e in E.itertuples():
        for s in e.coins.split(): items[f"{e.t:%Y%m%d%H}_{s}"] = (int(e.t.timestamp()) - 1800, s)

    def one(k):
        t, s = items[k]
        b = s if s in byn else s.replace("1000", "", 1) if s.startswith("1000") and s.replace("1000", "", 1) in byn else None
        if s == "SHIBUSDT" or b is None: b = "SHIB1000USDT" if "SHIB" in s else b
        if b is None: return None
        j = js(f"https://api.bybit.com/v5/market/kline?category=linear&symbol={b}&interval=1&start={t * 1000}&end={(t + 239 * 60) * 1000}&limit=240")
        y = ((j or {}).get("result") or {}).get("list") or []
        if len(y) < 200: return None
        x = js(f"https://fapi.binance.com/fapi/v1/klines?symbol={s}&interval=1m&startTime={t * 1000}&limit=240"); time.sleep(.1)
        if not x or x[0][0] != t * 1000: return None
        a = pd.DataFrame([[int(z[0]) // 1000, *map(float, z[1:5]), float(z[7]), float(z[10])] for z in x], columns=["t", "ao", "ah", "al", "ac", "aq", "atb"]).set_index("t")
        c = pd.DataFrame([[int(z[0]) // 1000, *map(float, z[1:5]), float(z[6])] for z in y], columns=["t", "bo", "bh", "bl", "bc", "bq"]).set_index("t")
        return a.join(c, how="inner").reset_index()
    loop("m1", list(items), one)


def idio():
    """Whole days of 1-minute bars for the coin-days of p2_daily.py (daily low or high over 2% apart on Binance and Bybit), largest gap first."""
    X = pd.read_parquet(D / "idio.parquet").drop_duplicates(["day", "coin"]); X = X[X.coin.map(str.isascii)]
    V1 = CD.parents[3] / "data/cache/binance_vision/perp_1h"; bn = {p.stem for p in V1.glob("*.parquet")}; by = {p.stem for p in (CD.parents[1] / "round17/venue/data/bybit_1d").glob("*.parquet")}
    name = lambda c, S_: next((n for n in (f"{c}USDT", f"1000{c}USDT", f"10000{c}USDT", f"1000000{c}USDT", f"{c}1000USDT") if n in S_), f"{c}USDT")
    items = {f"{r.day:%Y%m%d}_{r.coin}": (int(r.day.timestamp()), r.coin) for r in X.itertuples()}

    def one(k):
        t, c = items[k]; x = js(f"https://fapi.binance.com/fapi/v1/klines?symbol={name(c, bn)}&interval=1m&startTime={t * 1000}&limit=1440"); time.sleep(.15)
        if not x or len(x) < 1000 or x[0][0] != t * 1000: return None
        y = []
        for a in (t, t + 43200):
            j = js(f"https://api.bybit.com/v5/market/kline?category=linear&symbol={name(c, by)}&interval=1&start={a * 1000}&end={(a + 43140) * 1000}&limit=1000"); y += ((j or {}).get("result") or {}).get("list") or []; time.sleep(.05)
        if len(y) < 1000: return None
        a = pd.DataFrame([[int(z[0]) // 1000, *map(float, z[1:5]), float(z[7]), float(z[10])] for z in x], columns=["t", "ao", "ah", "al", "ac", "aq", "atb"]).set_index("t")
        b = pd.DataFrame([[int(z[0]) // 1000, *map(float, z[1:5]), float(z[6])] for z in y], columns=["t", "bo", "bh", "bl", "bc", "bq"]).drop_duplicates("t").set_index("t")
        return a.join(b, how="inner").reset_index()
    loop("idio", list(items), one)


for job in sys.argv[1:]: globals()[job]()
