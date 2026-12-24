"""When is an OKX daily value from? Compares the daily (1Dutc) series with OKX's own hourly series, coin by coin, at every offset; and the same for Gate."""
import time
import numpy as np, pandas as pd
from fetch_px import js
E = {"ttp": "long-short-position-ratio-contract-top-trader", "tta": "long-short-account-ratio-contract-top-trader", "ls": "long-short-account-ratio-contract"}


def okx(c, e, p, pages):
    out, end = [], ""
    for _ in range(pages):
        d = js(f"https://www.okx.com/api/v5/rubik/stat/contracts/{E[e]}?instId={c}-USDT-SWAP&period={p}&limit=100{end}")["data"]; time.sleep(.45)
        out += d
        if len(d) < 100: break
        end = f"&end={d[-1][0]}"
    return pd.Series({pd.Timestamp(int(x[0]), unit="ms"): float(x[1]) for x in out}).sort_index()


for c in ("SOL", "DOGE", "PEPE", "LAB"):
    for e in E:
        d, h = okx(c, e, "1Dutc", 1), okx(c, e, "1H", 14); res = {}
        for k in (-2, -1, 0, 1, 2, 12, 22, 23, 24, 25):
            v = h.reindex(d.index + pd.Timedelta(hours=k)); v.index = d.index; w = v.notna(); res[k] = (int(w.sum()), round(float((np.log(v[w] / d[w]).abs()).median()), 4))
        print(c, e, "days", len(d), "hours", len(h), "| median |log gap| between the day stamped D and the hour stamped D + k:", {k: v[1] for k, v in res.items()}, "n", res[0][0], flush=True)
g = js("https://api.gateio.ws/api/v4/futures/usdt/contract_stats?contract=DOGE_USDT&interval=1d&limit=60"); time.sleep(.3); h = js("https://api.gateio.ws/api/v4/futures/usdt/contract_stats?contract=DOGE_USDT&interval=1h&limit=1400")
g = pd.Series({pd.Timestamp(x["time"], unit="s"): float(x["top_lsr_size"]) for x in g}); h = pd.Series({pd.Timestamp(x["time"], unit="s"): float(x["top_lsr_size"]) for x in h})
print("Gate DOGE", {k: round(float(np.log(h.reindex(g.index + pd.Timedelta(hours=k)).to_numpy() / g.to_numpy())[np.isfinite(h.reindex(g.index + pd.Timedelta(hours=k)).to_numpy())].__abs__().mean()), 4) for k in (-1, 0, 1, 22, 23, 24)}, "hours", len(h))
