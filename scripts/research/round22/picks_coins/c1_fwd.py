"""What each coin did after each day: buy at the 04:00 UTC open of the next day, sell 1, 3, 7, 14 days later at the same hour. A coin that dies is sold at its last price.
data/fwd.npz: entry, ret{h} (price), fund{h} (sum of funding a long pays), mfe{h}, mae{h} (furthest high and low, share of the entry)."""
from lib import *

f = np.load(H / "data/hourly.npy", mmap_mode="r")
T0 = int(days[0].timestamp())
HS = (1, 3, 7, 14)
out = {k: np.full((len(days), len(coins)), np.nan, "float32") for k in ["entry", *(f"{a}{h}" for a in ("ret", "fund", "mfe", "mae") for h in HS)]}
for i, r in enumerate(coins.itertuples()):
    x = np.asarray(f[r.a:r.b])
    n = len(x)
    s = (T0 - r.t0) // 3600 + np.arange(len(days)) * 24 + FILL
    ok = (s >= 0) & (s < n)
    s = s[ok]
    if not len(s):
        continue
    live = x[s, 4] > 0
    e = x[s, 0]
    out["entry"][ok, i] = np.where(live, e, np.nan)
    cf = np.r_[0, np.cumsum(x[:, 5], dtype="float64")]
    for h in HS:
        z = s + 24 * h
        end = np.where(z < n, x[np.minimum(z, n - 1), 0], x[n - 1, 3])
        done = (z < n) | (r.t0 + 3600 * n < T0 + 86400 * (len(days) - 25))  # the store ends in November or December: an unfinished window is not a result
        q = live & done
        out[f"ret{h}"][ok, i] = np.where(q, end / e - 1, np.nan)
        out[f"fund{h}"][ok, i] = np.where(q, cf[np.minimum(z, n)] - cf[s], np.nan)
        pad = np.pad(x[:, 1], (0, 24 * h), constant_values=-np.inf)
        w = np.lib.stride_tricks.sliding_window_view(pad, 24 * h)[s].max(1)
        out[f"mfe{h}"][ok, i] = np.where(q, w / e - 1, np.nan)
        pad = np.pad(x[:, 2], (0, 24 * h), constant_values=np.inf)
        w = np.lib.stride_tricks.sliding_window_view(pad, 24 * h)[s].min(1)
        out[f"mae{h}"][ok, i] = np.where(q, w / e - 1, np.nan)
np.savez(H / "data/fwd.npz", **out)
for h in HS:
    v = out[f"ret{h}"]
    print(h, "filled", int(np.isfinite(v).sum()), "median %", {y: round(100 * float(np.nanmedian(v[days.year == y])), 2) for y in range(2020, 2027)})
