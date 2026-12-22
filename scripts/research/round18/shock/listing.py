"""Listing Decay Short v0 on hourly bars: shocks before entry, shocks while open, and the hunted-stop question. listing.py"""
import importlib.util, sys
import numpy as np
import pandas as pd
import events as V
H = V.H
sp = importlib.util.spec_from_file_location("p2panel", H.parents[1] / "round16/p2_data/panel.py"); pp = importlib.util.module_from_spec(sp); sp.loader.exec_module(pp)
CUT = pd.Timestamp("2024-01-01", tz="UTC")
FEE = {"binance": .0005, "bybit": .00055}; SLIP = {"major": 2e-4, "alt": 1e-3, "meme": 1e-2}


def walk(d, e, dist, fee, slip, stop_on="touch", exit_at=None, k=1.0, halt=None):
    """Short from bar 0's open. d: hourly o h l c arrays plus day number. stop_on: touch | close (hour must close beyond the stop,
    filled at the next open). exit_at: hour index whose open closes the trade. halt: hours in which the stop is switched off.
    Stops filled at the hour's worst price between stop and high (half way), not at the stop. Funding left out in every version."""
    fee, slip = fee * k, slip * k
    o, h, l, c, day = d
    stop, tgt, q, pnl, best, done = e + dist, e - 2 * dist, 1.0, -fee * e, e, False
    be = e * (1 - 2 * fee - 2 * slip)

    def out(px, i, why):
        f = px * (1 + slip); return (pnl + (e - f) * q - fee * f * q) / dist, i, why
    pend = False
    for i in range(len(o)):
        if i and day[i] != day[i - 1]:
            if day[i] - day[0] >= 60: return out(o[i], i, "time")
            if (e - best) / dist >= 1: stop = min(stop, be)
        if pend: return out(o[i], i, "stop")
        if exit_at is not None and i >= exit_at: return out(o[i], i, "event")
        live = halt is None or i not in halt
        if live and stop_on == "touch":
            if o[i] >= stop: return out(o[i], i, "stop")
            if h[i] >= stop: return out((stop + h[i]) / 2, i, "stop")
        if not done and l[i] <= e - dist:
            f = min(e - dist, o[i]) * (1 + slip); pnl += (e - f) * .5 - fee * f * .5; q, done = .5, True
        if l[i] <= tgt: return out(min(tgt, o[i]), i, "target")
        best = min(best, l[i])
        if live and stop_on == "close" and c[i] >= stop: pend = True
    return out(c[-1], len(o) - 1, "end")


if __name__ == "__main__":
    t = pd.read_parquet(H.parents[1] / "round17/listing/out/design_v0.parquet")
    t = t[t.time < CUT - pd.Timedelta(days=62)].reset_index(drop=True)
    M = V.Mkt("design"); E = V.market(M)
    bars = {}
    for r in t.itertuples():
        if (r.exchange, r.sym) not in bars:
            x = pp.load(r.sym, "1h", r.exchange); bars[r.exchange, r.sym] = x[x.index < CUT]
    rec = []; after = []
    for r in t.itertuples():
        x = bars[r.exchange, r.sym]; i0 = x.index.searchsorted(r.time); y = x.iloc[i0:i0 + 24 * 61]
        d = (*(y[k].to_numpy(float) for k in ("open", "high", "low", "close")), (y.index.floor("D").asi8 // y.index.floor("D")[:1].asi8[0] * 0 + (y.index.floor("D") - y.index[0].floor("D")).days).to_numpy())
        fee, sl = FEE[r.exchange], SLIP[r.cls]; e, S = d[0][0] * (1 - sl), r.dist
        R, i, why = walk(d, e, S, fee, sl)
        z = dict(sym=r.sym, time=r.time, R_day=r.R - r.fund_R, R=R, why=why, R2=walk(d, e, S, fee, sl, k=2.0)[0], close_stop=walk(d, e, S, fee, sl, "close")[0])
        # own sweep: hour trades above its previous 24h high (young coins have no longer history) and closes back under it
        g = x.iloc[max(i0 - 72, 0): i0 + i + 1]; hh = g.high.rolling(24, min_periods=24).max().shift(1)
        z["own_sweep_before"] = bool(((g.high > hh) & (g.close < hh))[:r.time - pd.Timedelta(hours=1)][-24:].any())
        z["own_pump_before"] = bool((g.close / g.open - 1)[:r.time - pd.Timedelta(hours=1)][-24:].ge(.08).any())
        p0 = M.idx.searchsorted(r.time)
        for nm, ev in E.items():
            w = ev[(ev < p0) & (ev >= p0 - 24)]; z["b_" + nm] = len(w) > 0
            inside = ev[(ev >= p0) & (ev < p0 + i - 1)]
            z["x_" + nm] = walk(d, e, S, fee, sl, exit_at=int(inside[0] - p0 + 1))[0] if len(inside) else R
            z["n_" + nm] = len(inside) > 0
            z["h_" + nm] = walk(d, e, S, fee, sl, halt=set(int(v - p0 + 1 + j) for v in inside for j in range(24)))[0] if len(inside) else R
        if why == "stop" and i + 1 < len(d[0]):
            st = d[3][i]                                                      # close of the stop hour
            for n in (24, 72, 168):
                if i + n < len(d[0]): after.append((r.sym, n, bool(d[3][i] < d[1][i] - .5 * (d[1][i] - d[2][i])), (st - d[3][i + n]) / S))
        rec.append(z)
    T = pd.DataFrame(rec); T.to_parquet(H / "cache/listing_design.parquet")
    f = lambda v: f"{v.mean():+.3f}R t {v.mean()/v.std()*len(v)**.5:+.1f} n {len(v)}"  # noqa: E731
    print("hourly rebuild", f(T.R), "| daily walker without funding", f(T.R_day), "| corr %.3f" % T.R.corr(T.R_day), "| 2x cost", f(T.R2), "| stops", (T.why == "stop").sum())
    print("stop only on an hourly close:", f(T.close_stop), "| change", f(T.close_stop - T.R), " odd %+.3f even %+.3f" % tuple((T.close_stop - T.R)[(T.time.dt.quarter % 2 == q)].mean() for q in (1, 0)))
    A = pd.DataFrame(after, columns=["sym", "n", "wick", "R"])
    print("after a stop, R the short would still have made:"); print(A.groupby(["n", "wick"]).R.agg(["count", "mean", "median"]).round(2).to_string())
    rows = []
    for nm in ["own_sweep_before", "own_pump_before"] + ["b_" + e for e in E]:
        a = T.R[T[nm]]; rows.append(("block entry: " + nm, len(a), a.mean() if len(a) else np.nan, T.R[~T[nm]].mean(), T.R[~T[nm]].sum() - T.R.sum()))
    for e in E:
        g = T["n_" + e]; rows += [("exit on " + e, g.sum(), T.R[g].mean(), T["x_" + e][g].mean(), (T["x_" + e] - T.R).sum()), ("stop off 24h after " + e, g.sum(), T.R[g].mean(), T["h_" + e][g].mean(), (T["h_" + e] - T.R).sum())]
    o = pd.DataFrame(rows, columns="overlay trades_hit R_base R_other_or_new total_R_change".split()); o.to_csv(H / "out/listing_design.csv", index=False)
    print(o.round(3).to_string(index=False))
