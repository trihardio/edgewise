"""Crash Candle: buy a coin after a 15m bar that falls more than 5 of its own sigmas, sell 2 hours later.

Universe: Binance perps while among the 40 most traded (ranked on earlier bars), no memecoins. Sigma: 7 days of 15m
returns, before the bar. Entry at the next bar's open, one position a coin. Account: 5% of equity a trade, at most 20
open (1x), sharpest drop first. Usage: crash_candle.py design|sealed (sealed: once, and only after the freeze)."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parents[1] / "round16/p2_data"), str(HERE.parents[1] / "round16/p2_crypto")]
import lib  # noqa: E402
import panel  # noqa: E402

SIGMA, HOLD, STAKE, SLOTS = 5.0, 8, 0.05, 20
WIN = {"design": ("2021-01-01", "2024-01-01"), "sealed": ("2024-01-01", "2026-12-01")}


def events(a, z, seed=0):
    a, z = pd.Timestamp(a, tz="UTC"), pd.Timestamp(z, tz="UTC")
    mem = {}
    for m in pd.period_range(a.tz_localize(None), z.tz_localize(None) - pd.Timedelta(days=1), freq="M"):
        for e, s in panel.members(str(m), "1-40"):
            if e == "binance" and lib.coin_class(s) != "meme":
                mem.setdefault(s, set()).add(str(m))
    rng, out, rnd = np.random.default_rng(seed), [], []
    for s, months in mem.items():
        d = panel.load(s, "15m", "binance")[["open", "low", "close"]]
        d = d[(d.index >= a - pd.Timedelta(days=30)) & (d.index < z)]
        d = d.reindex(pd.date_range(d.index[0], d.index[-1], freq="15min"))
        r = d.close.pct_change(fill_method=None)
        zs = (r / r.rolling(672, min_periods=300).std().shift(1)).to_numpy()
        o, lo = d.open.to_numpy(), d.low.to_numpy()
        ok = (d.index >= a) & d.index.tz_localize(None).to_period("M").astype(str).isin(list(months))
        ok &= np.arange(len(d)) < len(d) - HOLD - 3
        c = 2 * (lib.FEE["binance"] + lib.SLIP[lib.coin_class(s)])
        last = -99
        for i in np.flatnonzero(ok & (zs < -SIGMA)):
            if i < last:                                      # still in the last one
                continue
            g, late = o[i + 1 + HOLD] / o[i + 1] - 1, o[i + 2 + HOLD] / o[i + 2] - 1
            if np.isfinite(g):
                out.append((d.index[i + 1], s, zs[i], g, late, lo[i + 1:i + 1 + HOLD].min() / o[i + 1] - 1, c))
                last = i + 1 + HOLD
        p = np.flatnonzero(ok & np.isfinite(zs))
        n = sum(x[1] == s for x in out)
        if n and len(p):
            k = rng.choice(p, (200, n))
            rnd.append(np.nansum(o[k + 1 + HOLD] / o[k + 1] - 1, axis=1))
    e = pd.DataFrame(out, columns="t sym z g late mae c".split()).sort_values(["t", "z"], ignore_index=True)
    return e, np.sum(rnd, axis=0) / len(e)


def account(e, k=1.0, extra=0.0):
    eq, busy, days = 1.0, [], {}
    for q in e.itertuples():
        done = [b for b in busy if b[0] <= q.t]
        for t, pnl in done:
            eq += pnl
            days[t.floor("D")] = eq
        busy = [b for b in busy if b[0] > q.t]
        if len(busy) < SLOTS:
            busy.append((q.t + pd.Timedelta(minutes=15 * HOLD), eq * STAKE * (q.g - k * q.c - extra)))
    for t, pnl in busy:
        eq += pnl
        days[t.floor("D")] = eq
    s = pd.Series(days).sort_index()
    s = s.reindex(pd.date_range(s.index[0], s.index[-1], freq="D")).ffill()
    x = s.pct_change().fillna(0)
    yrs = len(s) / 365.25
    return dict(cagr=(s.iloc[-1] ** (1 / yrs) - 1) * 100, dd=(1 - s / s.cummax()).max() * 100, sharpe=x.mean() / x.std() * 365 ** .5)


if __name__ == "__main__":
    mode = sys.argv[1]
    f = HERE / f"{mode}.txt"
    if mode == "sealed":
        assert (HERE / "FREEZE.md").exists() and not f.exists(), "needs FREEZE.md, and is read once"
    e, rnd = events(*WIN[mode])
    e.to_csv(HERE / f"events_{mode}.csv", index=False)
    x, day = e.g - e.c, e.t.dt.floor("D")
    w, l_ = x[x > 0].mean(), -x[x <= 0].mean()
    grp = [v.to_numpy() for _, v in x.groupby(day)]
    rng = np.random.default_rng(1)
    boot = [np.concatenate([grp[i] for i in rng.integers(0, len(grp), len(grp))]).mean() * 100 for _ in range(1500)]
    best = x.groupby(day).sum().nlargest(10).index
    L = [f"{mode}: {len(e)} trades on {day.nunique()} days, {e.sym.nunique()} coins",
         f"gross {e.g.mean()*100:+.2f}%  net 1x {x.mean()*100:+.2f}%  net 2x {(e.g-2*e.c).mean()*100:+.2f}%  median {x.median()*100:+.2f}%  win {100*(x>0).mean():.0f}% (needs {100*l_/(w+l_):.0f}%)  PF {x[x>0].sum()/-x[x<=0].sum():.2f}",
         f"day-clustered 5th pct {np.percentile(boot, 5):+.2f}%  without best 10 days {x[~day.isin(best)].mean()*100:+.2f}%  one bar late {(e.late-e.c).mean()*100:+.2f}%  worst dip in a trade, median {e.mae.median()*100:.1f}%",
         f"random entries, same coins: gross mean {rnd.mean()*100:+.2f}%, 95th pct {np.percentile(rnd, 95)*100:+.2f}%",
         "by year: " + "  ".join(f"{y}: {v.mean()*100:+.2f}% (n{len(v)})" for y, v in x.groupby(e.t.dt.year))]
    for nm, kw in (("1x cost", {}), ("2x cost", {"k": 2.0}), ("1x + 0.5% crash slippage a trade", {"extra": .005})):
        a = account(e, **kw)
        L.append(f"account, {nm}: {a['cagr']:+.1f}% a year, drawdown {a['dd']:.1f}%, Sharpe {a['sharpe']:.2f}")
    f.write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))
