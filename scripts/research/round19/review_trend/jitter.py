"""How much of the headline is the luck of which near-equal versions made the top 20, and do the absent coins matter."""
import json, os, subprocess, sys, time, urllib.request
import numpy as np
if len(sys.argv) == 1:
    from rot import *
    R = np.load(H / "data/grid.npz")["R"]; a0 = ybounds(2020)[0]; a22 = ybounds(2022)[0] - a0; rng = np.random.default_rng(3); mon = (dates.year * 12 + dates.month).to_numpy(); out = []
    maj = COST.copy(); maj[np.isin(base, ["BNBUSDT", "SOLUSDT", "XRPUSDT"])] = .0012; print("lab's five majors at 2 bps", stats(chain(R, cost=maj)[0], dates[a0:])["cagr"])
    W = np.empty((T, N))
    for n in range(100):
        dropm = rng.choice(np.unique(mon), int(len(np.unique(mon)) * .1), replace=False); keep = ~np.isin(mon, dropm); WW = np.zeros((T, N))
        for y in range(2020, 2027):
            a, b = ybounds(y); q = R[:, 1:a][:, keep[1:a]]; p = np.argsort(-q.mean(1) / (q.std(1) + 1e-12), kind="stable")[:20]
            for j in p: WW[a - 1:min(b - 1, T)] += weights(VERS[j], W)[a - 1:min(b - 1, T)] / 20
        r = sim(WW)[0][a0:]
        s = (np.prod(1 + r) ** (365 / len(r)) - 1) * 100; u = r[a22:]; out.append((s, r.mean() / r.std() * 365 ** .5, (np.prod(1 + u) ** (365 / len(u)) - 1) * 100, u.mean() / u.std() * 365 ** .5))
    o = np.array(out)
    for i, k in enumerate(("cagr", "sharpe", "cagr 2022 on", "sharpe 2022 on")): print(k, "p5/median/p95", np.percentile(o[:, i], [5, 50, 95]).round(2))
    print("share of draws at or above the lab's 67.1%", (o[:, 0] >= 67.1).mean())
else:                                                     # rebuild with coins the name filter lost
    from pathlib import Path
    H = Path(__file__).resolve().parent; Z = dict(np.load(H / "data/panel.npz")); D = {d: i for i, d in enumerate(Z["dates"])}; T = len(D); add = {}
    for b in ("JUP", "SYRUP", "A", "C", "D", "F", "G", "S", "T", "U", "W", "MON", "BANANA"):
        s = b + "USDT"; t0, m = 1502928000000, np.full((T, 5), np.nan)
        if s in Z["names"]: continue
        while True:
            try: x = json.loads(urllib.request.urlopen(f"https://data-api.binance.vision/api/v3/klines?symbol={s}&interval=1d&startTime={t0}&limit=1000", timeout=20).read())
            except Exception as e: x = []; print(s, e)
            for q in x:
                i = D.get(time.strftime("%Y-%m-%d", time.gmtime(q[0] / 1000)))
                if i is not None and float(q[7]) > 0: m[i] = [float(q[j]) for j in (1, 2, 3, 4, 7)]
            if len(x) < 1000: break
            t0 = x[-1][0] + 1
        if np.isfinite(m[:, 0]).sum() > 30: add[s] = m
    print("added", {s: int(np.isfinite(m[:, 0]).sum()) for s, m in add.items()})
    Z["names"] = np.r_[Z["names"], list(add)]
    for j, k in enumerate(("open", "high", "low", "close", "qv")): Z[k] = np.column_stack([Z[k], *[m[:, j] for m in add.values()]])
    np.savez_compressed(H / "data/panel_plus.npz", **Z)
