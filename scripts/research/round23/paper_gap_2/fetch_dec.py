"""For the December replay: every funding stamp from 1 to 30 November 2026 and 4-hour bars since 28 November, all coin perps."""
import env, time
import pandas as pd
B, D = "https://fapi.binance.com/fapi/v1", env.HERE / "data"
a, Z, rows = 1793491200000 - 86400000, 1796083199999, {}
while True:
    got = env.get(f"{B}/fundingRate", startTime=a, endTime=Z, limit=1000)
    rows |= {(r["symbol"], r["fundingTime"]): (float(r["fundingRate"]), float(r.get("markPrice") or "nan")) for r in got}
    if len(got) < 1000: break
    a = got[-1]["fundingTime"]; time.sleep(.3)
f = pd.DataFrame([(s, t, *v) for (s, t), v in rows.items()], columns=["sym", "t", "rate", "mark"]); f.to_parquet(D / "funding_nov.parquet"); print(len(f), pd.to_datetime(f.t.min(), unit="ms"), pd.to_datetime(f.t.max(), unit="ms"), f.sym.nunique(), flush=True)
out = []
for p in sorted((D / "minutes").glob("*.parquet")):
    try:
        with env.binance_budget.bulk(): r = env._real(f"{B}/klines", symbol=p.stem, interval="4h", startTime=1795824000000, endTime=1798158239999, limit=200)
    except Exception as e: print("failed", p.stem, e); continue
    out.append(pd.DataFrame([[int(q[0]), float(q[1])] for q in r], columns=["t", "open"]).assign(sym=p.stem)); time.sleep(.05)
x = pd.concat(out).pivot(index="t", columns="sym", values="open"); x.to_parquet(D / "h4.parquet"); print(x.shape, pd.to_datetime(x.index[[0, -1]], unit="ms"))
