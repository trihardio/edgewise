"""Daily candles (00:00 UTC) of every USDT perp on Gate, MEXC and KuCoin, dead names of the round 20 carry panel asked for too, and Gate spot for perps
the panel has no spot for. One request at a time. Resumes: a file that exists is not fetched again. Usage: fetch_px.py gate mexc kucoin gspot"""
import json, sys, time
from pathlib import Path
import pandas as pd, requests
H = Path(__file__).resolve().parent; D = H / "data"; CD = H.parents[1] / "round20/carry/data"
S = requests.Session(); S.headers["User-Agent"] = "paper-research-reader"
END = 1798070400  # 2026-12-24 00:00


def js(u, tries=6):
    for k in range(tries):
        try:
            r = S.get(u, timeout=30)
            if r.status_code in (400, 404): return None
            if r.status_code == 429: time.sleep(5 * (k + 1)); continue
            r.raise_for_status(); return r.json()
        except requests.RequestException as e: err = e; time.sleep(2 * (k + 1))
    raise RuntimeError(u[:150])


def gate(c):
    out = []
    j = js(f"https://api.gateio.ws/api/v4/futures/usdt/candlesticks?contract={c}_USDT&interval=1d&limit=1999")
    return None if not j else pd.DataFrame([(x["t"], x["o"], x["h"], x["l"], x["c"], x["sum"]) for x in j], columns=list("tohlcq")).astype(float)


def mexc(c):
    j = js(f"https://contract.mexc.com/api/v1/contract/kline/{c}_USDT?interval=Day1&start={END - 1990 * 86400}&end={END}")
    d = (j or {}).get("data") or {}
    return None if not d.get("time") else pd.DataFrame(dict(t=d["time"], o=d["open"], h=d["high"], l=d["low"], c=d["close"], q=d["amount"])).astype(float)


def kucoin(c):
    out, e = [], END
    while e > 1609459200:
        j = js(f"https://api-futures.kucoin.com/api/v1/kline/query?symbol={'XBT' if c == 'BTC' else c}USDTM&granularity=1440&from={(e - 199 * 86400) * 1000}&to={e * 1000}")
        d = (j or {}).get("data") or []
        time.sleep(.12)
        if not d: break
        out += d; e = int(min(x[0] for x in d) / 1000) - 86400
    return None if not out else pd.DataFrame([[x[0] / 1000, *x[1:5], x[6]] for x in out], columns=list("tohlcq")).astype(float).drop_duplicates("t").sort_values("t")


def gspot(c):
    out, e = [], END
    for _ in range(4):
        j = js(f"https://api.gateio.ws/api/v4/spot/candlesticks?currency_pair={c}_USDT&interval=1d&from={e - 998 * 86400}&to={e}")
        time.sleep(.12)
        if not j: break
        out += [(x[0], x[5], x[3], x[4], x[2], x[1]) for x in j]; e = int(min(int(x[0]) for x in j)) - 86400
        if len(j) < 900: break
    return None if not out else pd.DataFrame(out, columns=list("tohlcq")).astype(float).drop_duplicates("t").sort_values("t")


if __name__ == "__main__":
    J = lambda k: (lambda j: j if isinstance(j, list) else j["data"])(json.loads((D / f"lists/{k}.json").read_text()))
    spot = {c for v in ("spot", "gs", "bs", "ks") for c in pd.read_parquet(CD / f"p_{v}_o.parquet").columns}
    live = {"gate": [x["name"][:-5] for x in J("gate_perp")], "mexc": [x["symbol"][:-5] for x in J("mexc_perp") if x["symbol"].endswith("_USDT")],
            "kucoin": ["BTC" if x["baseCurrency"] == "XBT" else x["baseCurrency"] for x in J("kc_perp") if x["quoteCurrency"] == "USDT"]}
    gsp = {x["currency_pair"][:-5] for x in J("gate_spot") if x["currency_pair"].endswith("_USDT")}
    for v in sys.argv[1:]:
        O = D / f"px_{v}"; O.mkdir(exist_ok=True)
        if v == "gspot": L = sorted(set(live["gate"] + live["mexc"] + live["kucoin"]) & gsp - set(pd.read_parquet(CD / "p_gs_o.parquet").columns))
        else: L = sorted({c for c in live[v] if c in spot or c in gsp} | spot)
        n = 0
        for i, c in enumerate(L):
            if not c.isascii() or "/" in c or list(O.glob(f"{c}.*")): continue
            try: x = globals()[v](c)
            except RuntimeError as e: print("FAILED", e, flush=True); continue
            f = O / f"{c}.parquet"
            if x is None or not len(x): (O / f"{c}.none").touch()
            else: x.to_parquet(O / "tmp"); (O / "tmp").rename(f); n += 1
            time.sleep(.12)
            if i % 100 == 0: print(v, i, len(L), n, flush=True)
        print(v, "done", len(L), n, flush=True)
