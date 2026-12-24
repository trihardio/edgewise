"""Binance days (140), 1-minute bars since 21 December 22:00 UTC and all funding since 1 December, for every coin perp."""
import env, sys, time
import numpy as np, pandas as pd
from lemma.forwardtest import flow_book as fb
env.patch()
B = "https://fapi.binance.com/fapi/v1"
A, Z = 1797890400000, 1798095600000 - 1    # 21 Dec 22:00, 24 Dec 07:00 UTC
info = env.get(f"{B}/exchangeInfo")["symbols"]
syms = sorted(s["symbol"] for s in info if s.get("contractType") == "PERPETUAL" and s.get("quoteAsset") == "USDT" and s.get("underlyingType") == "COIN")
print(len(syms), "perps", flush=True)
what = sys.argv[1]
live = {s["symbol"] for s in info if s["status"] == "TRADING"}
t0 = time.time()
if what == "funding":
    a, rows = 1796083200000, {}          # 1 Dec 2026 00:00 UTC
    while True:
        got = env.get(f"{B}/fundingRate", startTime=a, endTime=Z, limit=1000)
        rows |= {(r["symbol"], r["fundingTime"]): (float(r["fundingRate"]), float(r.get("markPrice") or "nan")) for r in got}
        if len(got) < 1000: break
        a = got[-1]["fundingTime"]
    f = pd.DataFrame([(s, t, *v) for (s, t), v in rows.items()], columns=["sym", "t", "rate", "mark"])
    f.to_parquet(env.HERE / "data" / "funding.parquet"); print(len(f), pd.to_datetime(f.t.min(), unit="ms"), pd.to_datetime(f.t.max(), unit="ms"))
else:
    out, end = [], time.time() + float(sys.argv[2])
    done = 0
    for s in syms:
        if time.time() > end: print("time is up at", s, done); sys.exit(3)
        if what == "days":
            try: r = env.get(f"{B}/klines", symbol=s, interval="1d", limit=140, endTime=Z)
            except Exception as e: print("skipped", s, e, flush=True); continue
        else:
            r, a = [], A
            if s not in live: continue
            while a < Z:
                got = env.get(f"{B}/klines", symbol=s, interval="1m", startTime=a, endTime=Z, limit=1000)
                r += got
                if len(got) < 1000: break
                a = got[-1][0] + 60000
        done += 1
        if r: out.append(pd.DataFrame([[float(x) for x in q[:11]] for q in r], columns=["t","open","high","low","close","v","ct","qv","n","tb","taker"]).assign(sym=s))
    d = pd.concat(out, ignore_index=True)[["sym","t","open","high","low","close","qv","taker"]]
    d["t"] = d.t.astype("int64"); d.to_parquet(env.HERE / "data" / f"{what}.parquet"); print(what, len(d), d.sym.nunique(), round(time.time() - t0))
