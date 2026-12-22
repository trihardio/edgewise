"""What a resting order really pays. For every coin-day in the top 100: post at the 00:00 open, wait W minutes, then take.

The order goes in at 00:15 at that moment's price and fills only if a bar trades PEN bps through it (majors 1, others 5). Not
filled: market order at the window's close, taker fee and slippage as in the book. Cost is measured against the 00:00
open, so the 15 minutes of delay and the chase after a runaway coin are both charged. `take`: market order at 00:15.
"""
from lib import *
import sys
B15 = HERE.parents[1] / "round16/p2_data/binance/15m"
WIN = {"1h": 5, "4h": 16, "8h": 32}
if __name__ == "__main__":
    P = Panel(); L = pd.read_parquet(HERE / "data/long.parquet", columns=["d", "s"])
    O = {f"{a}_{w}": np.full((len(P.idx), len(P.cols)), np.nan, np.float32) for a in ("buy", "sell") for w in WIN}
    fills = {k: [] for k in O}
    for s, g in L.groupby("s"):
        sym = P.cols[s].split(":")[1]; f = B15 / f"{sym}.parquet"
        if not f.exists():
            continue
        d = pd.read_parquet(f, columns=["open", "high", "low", "close"]); d = d[d.index.hour < 8]
        day = P.idx.get_indexer(d.index.floor("D")); slot = (d.index.hour * 4 + d.index.minute // 15).to_numpy()
        ok = day >= 0; cube = np.full((len(P.idx), 32, 4), np.nan); cube[day[ok], slot[ok]] = d.to_numpy()[ok]
        want = np.zeros(len(P.idx), bool)
        dd = g.d.to_numpy().astype(int)
        for lag in range(1, 16):                                     # tranches keep trading a coin after it leaves the list
            want[np.minimum(dd + lag, len(P.idx) - 1)] = True
        o = cube[:, 0, 0]; slip = 2e-4 if sym in MAJ else 1e-3
        for w, n in WIN.items():
            p0, pen = cube[:, 1, 0], 1e-4 if sym in MAJ else 5e-4
            lo, hi, end = np.nanmin(cube[:, 1:n, 2], 1), np.nanmax(cube[:, 1:n, 1], 1), cube[:, n - 1, 3]
            fb, fs = lo < p0 * (1 - pen), hi > p0 * (1 + pen)
            b = np.where(fb, p0 / o - 1 + 2e-4, end / o - 1 + 5e-4 + slip); q = np.where(fs, 1 - p0 / o + 2e-4, 1 - end / o + 5e-4 + slip)
            O[f"buy_{w}"][want, s], O[f"sell_{w}"][want, s] = b[want], q[want]
            fills[f"buy_{w}"].append(fb[want & ~np.isnan(o)].mean()); fills[f"sell_{w}"].append(fs[want & ~np.isnan(o)].mean())
    for k, v in O.items():
        np.save(HERE / f"data/exec_{k}.npy", v); print(k, "fill", round(np.nanmean(fills[k]), 3), "mean cost bps", round(np.nanmean(v) * 1e4, 2), "clipped 5%", round(np.nanmean(np.clip(v, -.05, .05)) * 1e4, 2), "have", int((~np.isnan(v)).sum()))
