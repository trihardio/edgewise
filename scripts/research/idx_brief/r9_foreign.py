# ruff: noqa  (exploratory research script, kept as the record of what was tested; see RESEARCH_LOG.md)
"""In-sample only: do the exchange's foreign-flow, trade-size and flow features predict returns?

Run: .venv/bin/python -W ignore scripts/research/idx_brief/r9_foreign.py
Uses the brief's own Context (exchange summaries, split-adjusted, stocks listed on each day).
"""
import warnings

warnings.filterwarnings("ignore")
import numpy as np
import pandas as pd

from edgewise.brief import backtest, build

IS0, IS1 = backtest.IS_START, backtest.IS_END
ctx = build.Context.load()
f, p = ctx.f, ctx.p
idx = ctx.dates
ism = (idx >= IS0) & (idx <= IS1)
liq = f["liquid"]
o, c = p["open"], p["close"]
FB, FS = ctx.idx_cfg["fees"]["buy_pct"] / 100, ctx.idx_cfg["fees"]["sell_pct"] / 100
lab = {"o2c1": c.shift(-1) / o.shift(-1) - 1, "c2c1": c.shift(-1) / c - 1,
       "sw5": c.shift(-5) / o.shift(-1) - 1, "sw10": c.shift(-10) / o.shift(-1) - 1}
print(f"source: {'exchange summaries' if 'fbuy' in p else 'yahoo'} | sessions {len(idx)} | IS days {int(ism.sum())} | "
      f"stocks {c.shape[1]} | liquid/day median {int(liq[ism].sum(axis=1).median())}")
for la, x in lab.items():
    v = x.where(liq)[ism].stack().dropna()
    print(f"base {la}: mean {v.mean() * 100:+.3f}% median {v.median() * 100:+.3f}% >0 {100 * (v > 0).mean():.1f}%")


def ic(fe: str, la: str) -> pd.Series:
    a, b = f[fe].where(liq)[ism], lab[la][ism]
    return a.rank(axis=1).corrwith(b.rank(axis=1), axis=1).dropna()


feats = [k for k in ("fflow5", "fflow20", "fpart", "ticket", "flow5", "flow20", "cost_gap", "ret1", "clv", "atrp", "hi20")
         if k in f]
print(f"\n{'feature':9s} | " + " | ".join(f"{la:>14s}" for la in lab))
for fe in feats:
    row = []
    for la in lab:
        r = ic(fe, la)
        row.append(f"{r.mean():+.3f} t{r.mean() / r.std() * np.sqrt(len(r)):+5.1f}")
    print(f"{fe:9s} | " + " | ".join(f"{x:>14s}" for x in row))
print("\nyearly IC, sw5:")
for fe in feats[:4]:
    r = ic(fe, "sw5")
    print(f"  {fe:8s} " + " ".join(f"{y}:{v:+.3f}" for y, v in r.groupby(r.index.year).mean().items()))

print("\nnet-of-fees return by quantile bucket [lowest 10% .. highest 10%], buy next open:")
for n in (1, 5, 10):
    ret = (c.shift(-n) * (1 - FS)) / (o.shift(-1) * (1 + FB)) - 1
    for fe in feats[:4]:
        q = f[fe].where(liq)[ism].rank(axis=1, pct=True)
        cells = []
        for a, b in ((0, .1), (.1, .3), (.3, .7), (.7, .9), (.9, 1.01)):
            x = ret[ism].where((q > a) & (q <= b)).stack().dropna()
            cells.append(f"{x.mean() * 100:+.2f}")
        print(f"  hold {n:2d} {fe:8s}: " + "  ".join(cells))

print("\ncombos, hold 5 and 10, net of fees:")


def stat(name: str, n: int, mask: pd.DataFrame) -> None:
    ret = (c.shift(-n) * (1 - FS)) / (o.shift(-1) * (1 + FB)) - 1
    x = ret.where(mask & liq)[ism].stack().dropna()
    if len(x) < 50:
        print(f"  {name:52s} hold {n:2d}: n {len(x)}")
        return
    d = ret.where(mask & liq)[ism].mean(axis=1).dropna()
    yr = x.groupby(x.index.get_level_values(0).year).mean() * 100
    print(f"  {name:52s} hold {n:2d}: n {len(x):6d} mean {x.mean() * 100:+.2f}% med {x.median() * 100:+.2f}% "
          f"win {100 * (x > 0).mean():4.1f}% t {d.mean() / d.std() * np.sqrt(len(d)):+5.1f} | "
          + " ".join(f"{y}:{v:+.2f}" for y, v in yr.items()))


if "fflow5" in f:
    up = (f["d20"] > 0) & (f["d50"] > 0)
    for n in (5, 10):
        stat("all liquid", n, liq)
        stat("fflow5 >= +10% of value", n, f["fflow5"] >= 0.10)
        stat("fflow5 >= +10% and fflow20 >= +5%", n, (f["fflow5"] >= 0.10) & (f["fflow20"] >= 0.05))
        stat("fflow5 >= +10%, above MA20 and MA50", n, (f["fflow5"] >= 0.10) & up)
        stat("fflow5 >= +10%, above MAs, atr <= 5%", n, (f["fflow5"] >= 0.10) & up & (f["atrp"] <= 0.05))
        stat("fflow5 <= -10% of value (foreign selling)", n, f["fflow5"] <= -0.10)
        stat("ticket >= 2x usual trade size and up day", n, (f["ticket"] >= 2) & (f["ret1"] > 0))
        stat("ticket >= 2x and fflow5 > 0", n, (f["ticket"] >= 2) & (f["fflow5"] > 0))
    # the market as a whole: does today's net foreign flow say anything about tomorrow's index move?
    net = f["fnet"].sum(axis=1)
    val = p["value"].sum(axis=1)
    share = (net / val)[ism]
    nxt = (ctx.index["close"].shift(-1) / ctx.index["close"] - 1)[ism]
    ok = share.notna() & nxt.notna()
    print(f"\nmarket: net foreign / value today vs IHSG next day: corr {np.corrcoef(share[ok], nxt[ok])[0, 1]:+.3f} | "
          f"sign agreement {100 * ((share[ok] > 0) == (nxt[ok] > 0)).mean():.1f}% | n {int(ok.sum())}")
    for lo, hi, nm in ((-9, -0.03, "net sell > 3% of value"), (-0.03, 0.03, "between"), (0.03, 9, "net buy > 3% of value")):
        m = ok & (share > lo) & (share <= hi)
        print(f"   {nm:24s} n {int(m.sum()):4d} IHSG up next day {100 * (nxt[m] > 0).mean():.1f}% avg {100 * nxt[m].mean():+.3f}%")
