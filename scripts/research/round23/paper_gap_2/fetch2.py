"""Everything needed since round 22's copy ended (24 December 07:00 UTC): funding, 1-minute bars and the newest daily bars.  fetch2.py funding|minutes|days <end ms> <seconds>"""
import env, sys, time
import numpy as np, pandas as pd
B, D = "https://fapi.binance.com/fapi/v1", env.HERE / "data"
OLD = env.HERE.parents[1] / "round22/paper_gap/data"
what, Z, stop = sys.argv[1], int(sys.argv[2]), time.time() + float(sys.argv[3])
A = 1798095600000                                                      # 24 Dec 07:00 UTC
info = env.get(f"{B}/exchangeInfo")["symbols"]
live = sorted(s["symbol"] for s in info if s["status"] == "TRADING" and s.get("contractType") == "PERPETUAL" and s.get("quoteAsset") == "USDT" and s.get("underlyingType") == "COIN")
print(len(live), "perps", flush=True)
if what == "funding":
    a, rows = 1798070400000, {}                                        # 24 Dec 00:00
    while True:
        got = env.get(f"{B}/fundingRate", startTime=a, endTime=Z, limit=1000)
        rows |= {(r["symbol"], r["fundingTime"]): (float(r["fundingRate"]), float(r.get("markPrice") or "nan")) for r in got}
        if len(got) < 1000: break
        a = got[-1]["fundingTime"]
    f = pd.DataFrame([(s, t, *v) for (s, t), v in rows.items()], columns=["sym", "t", "rate", "mark"])
    f = pd.concat([pd.read_parquet(OLD / "funding.parquet"), f]).drop_duplicates(["sym", "t"], keep="last"); f.to_parquet(D / "funding.parquet"); print(len(f), pd.to_datetime(f.t.max(), unit="ms"))
else:
    P = D / what; P.mkdir(exist_ok=True)
    for s in live:
        if (P / f"{s}.parquet").exists(): continue
        if time.time() > stop: print("time is up at", s); sys.exit(3)
        try:
          with env.binance_budget.bulk(): r = env._real(f"{B}/klines", symbol=s, interval="1m", startTime=A, endTime=Z, limit=1500) if what == "minutes" else env._real(f"{B}/klines", symbol=s, interval="1d", startTime=1797984000000, endTime=Z, limit=5)
        except Exception as e: print("failed", s, e, flush=True); time.sleep(3); continue
        if r:
            d = pd.DataFrame([[float(x) for x in q[:11]] for q in r], columns=["t","open","high","low","close","v","ct","qv","n","tb","taker"]).assign(sym=s)
            d["t"] = d.t.astype("int64"); d[["sym","t","open","high","low","close","qv","taker"]].to_parquet(P / f"{s}.parquet")
        time.sleep(.35 if what == "minutes" else .05)
    n = len(list(P.glob("*.parquet"))); print(what, n, "of", len(live), flush=True)
