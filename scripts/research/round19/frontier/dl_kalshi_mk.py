"""Same Kalshi markets, only those that were a long shot on some Monday: daily high and low of real trades, to see if a resting order would have filled."""
import json, pandas as pd, concurrent.futures as cf
exec(open("dl_kalshi.py").read().split("CAT = {")[0])
M = {}
for l in open(D / "markets.jsonl"): x = json.loads(l); M.setdefault(x["t"], x)
r = pd.read_parquet("data/kal_weekly.parquet"); s = r[(r.vol >= 2000) & ((r.mid.between(.015, .2)) | (r.mid.between(.8, .985)))].t.unique(); out = D / "mk.jsonl"
done = {json.loads(l)["t"] for l in open(out)} if out.exists() else set(); print(len(s), flush=True)
def cd(t):
    m = M[t]; a, b = int(ts(m["open"])), int(ts(m["close"])); u = f"/historical/markets/{t}/candlesticks" if m["h"] else f"/series/{m['s']}/markets/{t}/candlesticks"
    c = g(f"{u}?start_ts={a}&end_ts={b}&period_interval=1440").get("candlesticks") or []; q = lambda y, k, w: (lambda z: float(z) if z is not None else None)((y.get(k) or {}).get(w + "_dollars") or (y.get(k) or {}).get(w))
    return json.dumps({"t": t, "c": [[x["end_period_ts"], q(x, "yes_bid", "close"), q(x, "yes_ask", "close"), q(x, "price", "high"), q(x, "price", "low"), q(x, "yes_bid", "high"), q(x, "yes_ask", "low"), float(x.get("volume_fp") or x.get("volume") or 0)] for x in c]})
with open(out, "a") as f, cf.ThreadPoolExecutor(6) as ex:
    for r_ in ex.map(cd, [t for t in s if t not in done]): f.write(r_ + "\n")
print("done", flush=True)
