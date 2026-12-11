"""F5 descriptive: raw (no fees, no ticks) overnight (close t -> open t+1) and intraday (open t -> close t) returns of
the top 20 eligible stocks by value traded at t-1, by year, design + validation only. Writes f5_raw.json."""
import json, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.argv = [sys.argv[0], "none"]
import run as R  # noqa: E402  (builds the calendar; its __main__ block does not run on import)
import common as C  # noqa: E402

out = {}
for t in range(61, R.NC):
    d = R.CAL[t]
    if not C.dnum("2015-01-01") <= d <= C.dnum("2022-12-31"):
        continue
    y = C.dstr(d)[:4]
    for s in R.top_n(t - 1):
        a, b = R.POS[s][t - 1], R.POS[s][t]
        if a < 0 or b != a + 1:
            continue
        S = R.ST[s]
        o = out.setdefault(y, {"on": [], "id": [], "tick_rt_pct": []})
        o["on"].append(S.o[b] / S.c[a] - 1)          # overnight into day t
        o["id"].append(S.c[b] / S.o[b] - 1)          # intraday on day t
        o["tick_rt_pct"].append(100 * 2 * C.tick(S.c[b]) / S.c[b])
res = {y: {"n": len(v["on"]), "overnight_mean_pct": round(100 * np.mean(v["on"]), 3),
           "intraday_mean_pct": round(100 * np.mean(v["id"]), 3), "two_ticks_pct": round(np.mean(v["tick_rt_pct"]), 3)}
       for y, v in sorted(out.items())}
json.dump(res, open(C.OUT / "f5_raw.json", "w"), indent=1)
for y, v in res.items():
    print(y, v)
