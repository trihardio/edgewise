"""The lab's own functions (imported, nothing written in its folder), its delivered v4 file: the falls of all nine accounts, then the same with limits measured from the previous day's close."""
import sys
from pathlib import Path
import numpy as np, pandas as pd
sys.dont_write_bytecode = True; ME = Path(__file__).resolve().parent; sys.path.insert(0, str(ME.parent / "rule_files"))
from base import *  # noqa
from hourly import w1  # noqa
m = panel(); patch(m); T = Table(m); days = T.days; sp = spec_of("idx-intraday-opening-range-break-v4", "scripts/research/round22/rule_files/yaml"); man = manage_of(sp); m["R"] = m["R"].ffill(); val = m["val20"].to_numpy(float); cols = {c[4:]: j for j, c in enumerate(m["C"].columns)}; Rr = m["R"].to_numpy(float)
for w, (a0, a1) in dict(replay=("2020-05-29", "2023-01-06"), design=("2025-04-24", "2026-12-21")).items():
    rows = {0: [], 1: []}; atl = 0
    for code in (c for c in (w1.design_codes() if w == "design" else w1.replay_codes()) if c in cols):
        df = w1.bars(w, code)
        if len(df) < 400: continue
        df = df[~df.index.duplicated()]; df.attrs["symbol"] = f"IDX:{code}"; j = cols[code]; ld_ = w1.local_day(df.index); d = days.searchsorted(ld_); pv = np.maximum(np.minimum(d, len(days)) - 1, 0); liq = val[pv, j] >= FLOOR; dt = days[np.minimum(d, len(days) - 1)]
        if not liq.any(): continue
        o, h, l, c = (df[x].to_numpy(float) for x in ("open", "high", "low", "close")); s = build_signals(sp, df); lu, ld = _locks(f"IDX:{code}", o, h, l, c); e = s["long_entry"].to_numpy(bool)
        if not e.any(): continue
        dist = s["stop_dist"].to_numpy(float); x = np.asarray(s["exit_long"], bool); dl = df.close.groupby(dt).transform("last").to_numpy(float); jd = {pd.Timestamp(v).tz_localize(None).normalize() for v in w1.jump_days(df)}
        last = df.close.groupby(dt).last(); pc = last.shift(1).reindex(dt).to_numpy(float); up = np.where(pc < 200, .35, np.where(pc <= 5000, .25, .2)); mv = o / pc - 1; one = (h == l) & (o == h)
        L = {0: (lu, ld), 1: (mv > up - .015, one & (mv <= -np.where(dt >= "2025-04-08", .13, .05)))}
        for k, (a_, b_) in L.items():
            for a, i, p, x_, px, r_, ds, why in walk(o, h, l, c, np.flatnonzero(e & liq).tolist(), dist, x, a_, b_, tick(c) / c, tick(h), man):
                if not any(dt[i] < v <= dt[x_] for v in jd): k_ = min(d[i], len(days) - 1); rows[k].append((j, pv[a], k_, p * T.cf[k_, j] / dl[i], min(d[x_], len(days) - 1), r_, ds, 3))
    pd.DataFrame([(T.cols[a][4:], days[c_], days[f_], g_, h_) for a, b_, c_, d_, f_, g_, h_, i_ in rows[0]], columns="sym buy sell ret dist".split()).to_csv(ME / f"data/lab_trades_{w}.csv", index=False)
    for k, nm in ((0, "lab as delivered"), (1, "daily limits")):
        t = pd.DataFrame(rows[k], columns=["j", "sig", "tin", "pin", "tout", "ret", "dist", "why"]); t["R"] = t.ret / t.dist; R = [account(T, t, start=a0, seed=i)[:a1] for i in range(9)]; q = sorted((stats(s_)["cagr"], stats(s_)["dd"], stats(s_)["sh"]) for s_ in R)
        g = t.sort_values("tin"); e = -1; n = 0
        for a, b in zip(g.tin, g.tout):
            if a > e: n += 1; e = b
        print(w, nm, len(t), "R", round(float(t.R.mean()), 2), "accounts (a year, fall, sharpe)", q, "| median hold", float((t.tout - t.tin).median()), "sessions, stretches that do not overlap", n, flush=True)
