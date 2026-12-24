"""Kalshi public data: lists of settled markets and one-minute quotes, many markets a request. kal.py list SERIES.. | kal.py quotes NAME FROM TO SERIES.."""
import sys, time, json, calendar, requests, pandas as pd, pathlib
D = pathlib.Path(__file__).parent / "data"; K = "https://api.elections.kalshi.com/trade-api/v2"
S = requests.Session(); S.headers["User-Agent"] = "paper-research-reader"
ts = lambda x: int(calendar.timegm(time.strptime(x[:19], "%Y-%m-%dT%H:%M:%S")))
fl = lambda x: float(x) if x not in (None, "") else float("nan")

def get(path, **q):
    for n in range(7):
        try:
            r = S.get(K + path, params=q, timeout=60)
            if r.status_code == 200: time.sleep(.12); return r.json()
            if r.status_code not in (429, 500, 502, 503, 504): raise RuntimeError(f"{r.status_code} {r.text[:200]}")
        except requests.RequestException as e: print("retry", type(e).__name__, flush=True)
        time.sleep(2 ** n)
    raise RuntimeError("gave up " + path)

def listing(series, hist=False):
    out, c = [], ""
    while True:
        j = get("/historical/markets" if hist else "/markets", series_ticker=series, limit=1000, cursor=c, **({} if hist else {"status": "settled"}))
        out += [(series, m["ticker"], ts(m["open_time"]), ts(m["close_time"]), m["result"], fl(m.get("volume_fp")), fl(m.get("floor_strike")), str(m.get("expiration_value")), m.get("event_ticker")) for m in j["markets"]]
        c = j.get("cursor") or ""
        if not c or not j["markets"]: break
    return pd.DataFrame(out, columns="series t open close result vol strike value event".split())

def quotes(name, a, z, L, w=2):
    """All minutes of every market in L that closes in (a, z]; w hours a request; one parquet a day."""
    for d0 in range(a, z, 86400):
        f = D / "q" / f"{name}_{time.strftime('%Y-%m-%d', time.gmtime(d0))}.parquet"
        if f.exists(): continue
        R = []
        for h in range(d0, d0 + 86400, w * 3600):
            b = L[(L.close > h) & (L.close <= h + w * 3600)]; n = min(100, 9900 // (w * 60 + 16))
            for i in range(0, len(b), n):
                for m in get("/markets/candlesticks", market_tickers=",".join(b.t[i:i + n]), start_ts=h - 900, end_ts=h + w * 3600, period_interval=1)["markets"]:
                    for c in m["candlesticks"]:
                        p = c["price"]; R.append((m["market_ticker"], c["end_period_ts"], fl(c["yes_bid"]["close_dollars"]), fl(c["yes_ask"]["close_dollars"]), fl(p.get("low_dollars")), fl(p.get("high_dollars")), fl(p.get("mean_dollars")), fl(c["volume_fp"])))
        f.parent.mkdir(exist_ok=True, parents=True); g = pd.DataFrame(R, columns="t ts bid ask lo hi mean vol".split()).astype({c: "float32" for c in "bid ask lo hi mean vol".split()}); g.to_parquet(f"{f}.part"); pathlib.Path(f"{f}.part").rename(f); print(f.name, len(g), g.t.nunique(), flush=True)

if __name__ == "__main__":
    if sys.argv[1] == "list":
        for s in sys.argv[2:]:
            h = s.endswith("+h"); s = s.removesuffix("+h"); f = D / f"list_{s}{'_h' if h else ''}.parquet"; x = listing(s, h)
            if x.empty: print(s, 'no settled market', flush=True); continue
            x.to_parquet(f)
            print(s, len(x), time.strftime("%Y-%m-%d %H:%M", time.gmtime(x.close.min())), time.strftime("%Y-%m-%d %H:%M", time.gmtime(x.close.max())), "volume a market", round(x.vol.median()), "yes", round((x.result == "yes").mean(), 3), flush=True)
    else:
        n, a, z = sys.argv[2:5]; L = pd.concat([pd.read_parquet(D / f"list_{s}.parquet") for s in sys.argv[5:]]).sort_values("close"); quotes(n, ts(a + "T00:00:00"), ts(z + "T00:00:00"), L)
