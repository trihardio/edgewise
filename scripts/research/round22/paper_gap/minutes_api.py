"""23 December 00:00 to 24 December 07:00 UTC, 1-minute bars from the API, patient with the shared request budget."""
import env, sys, time
import pandas as pd
B = "https://fapi.binance.com/fapi/v1"; Z = 1798095600000 - 1; A = 1797984000000
out = env.HERE / "data" / "min"
from pathlib import Path
want = [p.stem[3:] for p in sorted(out.glob("22_*.parquet"))]
end = time.time() + float(sys.argv[1]); n = 0
for s in want:
    p = out / f"23_{s}.parquet"
    if p.exists(): continue
    if time.time() > end: print("time is up at", s); break
    r, a = [], A
    try:
        while a < Z:
            got = env.get(f"{B}/klines", symbol=s, interval="1m", startTime=a, endTime=Z, limit=999)
            r += got
            if len(got) < 999: break
            a = got[-1][0] + 60000
    except Exception as e:
        print(s, type(e).__name__, str(e)[:80], flush=True); time.sleep(20); continue
    d = pd.DataFrame([[float(x) for x in q[:8]] for q in r], columns=["t","open","high","low","close","v","ct","qv"]); d["t"] = d.t.astype("int64")
    d[["t","open","high","low","close","qv"]].assign(sym=s).to_parquet(p); n += 1
print("read", n, "on disk", len(list(out.glob("23_*"))), "of", len(want))
