"""Real hourly opens for the December positions that stopped or ran, straight from Binance's public API."""
import json, urllib.request
from eng import *
t = pd.read_pickle(H / "data/dect_free.pkl"); t = t[t.h1 >= 60600]
for s in t.sort_values("ret").head(3).itertuples():
    u = f"https://fapi.binance.com/fapi/v1/klines?symbol={s.sym}&interval=1h&startTime={int(s.t0.timestamp() * 1000)}&limit=400"
    o = pd.Series([float(k[1]) for k in json.loads(urllib.request.urlopen(u, timeout=20).read())]); hit = np.flatnonzero(o >= 1.5 * o[0])
    print(s.sym, s.why, "mine: in %.5g out %.5g after %dh" % (s.x0, s.x1, s.h1 - s.h0), "| hourly:", f"stop seen at {hit[0]}h, filled {o[hit[0] + 1] / o[0] - 1:+.0%}" if len(hit) else f"no stop, max {o[:337].max() / o[0] - 1:+.0%}")
b = pd.read_pickle(H / "data/dect_free.pkl"); print(b[b.sym == "BTWUSDT"][["t0", "why", "ret"]].tail(2).to_string())
