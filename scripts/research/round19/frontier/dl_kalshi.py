"""Kalshi, the second venue: settled politics, economy, culture, science and company markets that lived 10+ days (daily price and weather ladders left out), with daily best bid and ask. Kept on size traded only, never on the answer."""
import json, time, sys, urllib.request, urllib.error, pathlib, datetime as T, concurrent.futures as cf, threading
D = pathlib.Path(__file__).parent / "data/kalshi"; D.mkdir(exist_ok=True); K = "https://api.elections.kalshi.com/trade-api/v2"; lock, nxt = threading.Lock(), [0.]
def g(u, gap=.22):
    for k in range(7):
        with lock: w = max(0, nxt[0] - time.time()); nxt[0] = max(nxt[0], time.time()) + gap
        time.sleep(w)
        try:
            with urllib.request.urlopen(K + u, timeout=60) as r: return json.loads(r.read())
        except urllib.error.HTTPError as e:
            if e.code in (400, 404): return {}
            time.sleep(2 * (k + 1))
        except Exception: time.sleep(2 * (k + 1))
    return {}
ts = lambda s: T.datetime.fromisoformat(s.replace("Z", "+00:00")).timestamp()
CAT = {"Politics", "Elections", "Entertainment", "Economics", "Science and Technology", "Companies", "World", "Health", "Social", "Transportation", "Culture"}
S = [x for x in g("/series?include_volume=true")["series"] if x["category"] in CAT and float(x.get("volume_fp") or 0) >= 200000]; S.sort(key=lambda x: __import__("hashlib").md5(x["ticker"].encode()).hexdigest()); S = S[:1000]; print(len(S), "series, a blind draw", flush=True)
mf = D / "markets.jsonl"; df = D / "series_done.txt"; have = set(df.read_text().split()) if df.exists() else set()
def one(s):
    out = []
    for base in ("/historical/markets?", "/markets?status=settled&"):
        cur, n = "", 0
        while n < 6:                       # daily and hourly series stop at 6,000 markets: they are short-lived and mostly filtered anyway
            d = g(f"{base}limit=1000&series_ticker={s['ticker']}" + (f"&cursor={cur}" if cur else "")); n += 1
            for m in d.get("markets") or []:
                if m.get("result") not in ("yes", "no") or float(m.get("volume_fp") or 0) < 2000 or ts(m["close_time"]) - ts(m["open_time"]) < 10 * 86400: continue
                out.append({"t": m["ticker"], "e": m["event_ticker"], "s": s["ticker"], "cat": s["category"], "open": m["open_time"], "close": m["close_time"], "exp": m.get("expected_expiration_time"), "last": m.get("latest_expiration_time"), "early": m.get("can_close_early"), "res": m["result"], "vol": float(m["volume_fp"]), "title": m.get("title"), "sub": m.get("yes_sub_title"), "h": base[1] == "h"})
            cur = d.get("cursor")
            if not cur: break
    return s["ticker"], out
with open(mf, "a") as f, open(df, "a") as q, cf.ThreadPoolExecutor(6) as ex:
    for i, fu in enumerate(cf.as_completed([ex.submit(one, s) for s in S if s["ticker"] not in have])):
        t, o = fu.result()
        f.write("".join(json.dumps(x) + "\n" for x in o)); q.write(t + "\n")
        if i % 50 == 0: f.flush(); q.flush(); print("series", i, flush=True)
M = {}
for l in open(mf): x = json.loads(l); M.setdefault(x["t"], x)
cfp = D / "candles.jsonl"; done = {json.loads(l)["t"] for l in open(cfp)} if cfp.exists() else set(); todo = [m for m in M.values() if m["t"] not in done]; todo.sort(key=lambda m: __import__("hashlib").md5(m["e"].encode()).hexdigest()); todo = todo[:7000]; print(len(M), "markets", len(todo), "to fetch", flush=True)
def cd(m):
    a, b = int(ts(m["open"])), int(ts(m["close"])); u = f"/historical/markets/{m['t']}/candlesticks" if m["h"] else f"/series/{m['s']}/markets/{m['t']}/candlesticks"
    c = g(f"{u}?start_ts={a}&end_ts={b}&period_interval=1440").get("candlesticks") or []; pick = lambda y, k: (y.get(k) or {}).get("close_dollars") or (y.get(k) or {}).get("close")
    return json.dumps({"t": m["t"], "c": [[x["end_period_ts"], pick(x, "yes_bid"), pick(x, "yes_ask"), float(x.get("volume_fp") or x.get("volume") or 0)] for x in c]})
with open(cfp, "a") as f, cf.ThreadPoolExecutor(6) as ex:
    for i, r in enumerate(ex.map(cd, todo)):
        f.write(r + "\n")
        if i % 2000 == 0: f.flush(); print("candles", i, flush=True)
print("done", flush=True)
