"""The live path (coin_horizons.inputs, then horizons.view) cut at 20 past dates, against the study numbers from my own panel.
Then every coin alive on 2026-11-27: are the numbers shown sensible?"""
import json

import numpy as np
import pandas as pd

from lemma.brief import horizons as hz
from lemma.research import coin_horizons as ch

O, D = "scripts/research/horizons/review_coins/", "data/cache/binance_vision/"
CO = hz.fitted("coin")
F, Y = CO["families"]["coin"]["spans"], CO["young"]
p = pd.read_parquet(O + "panel.parquet")
p = p[p.sym.str.endswith("~0")]


def close(s):
    return pd.read_parquet(D + f"spot_1d/{s}.parquet", columns=["close"]).close


def live(c):
    c = c.iloc[-ch.LOOK:]
    g = ch.inputs(c, CO)
    return hz.view("X", "X", c, g["family"], crypto=True, key=g["key"], p=g["p"], method="")


rng = np.random.default_rng(11)
base = p[p.t >= "2022-07-01"]
pick = [base[(base.n >= a) & (base.n <= b)].iloc[rng.integers(0, ((base.n >= a) & (base.n <= b)).sum())] for a, b, k in
        ((58, 62, 1), (30, 57, 2), (63, 115, 2), (120, 121, 1), (122, 300, 4), (301, 1000, 5), (1001, 1209, 2), (1210, 1210, 3)) for _ in range(k)]
worst, inside, tot = 0, 0, 0
for r in pick:
    s = r.sym[:-2]
    c = close(s)
    v = live(c[c.index <= r.t])
    young = r.n < 120
    fill = (r.own * r.n + Y["var"] * Y["w"]) / (r.n + Y["w"])
    q = {k: (fill if young or not np.isfinite(r[k]) else r[k]) for k in ("medium", "slow", "all")} | {"fast": r.fast}
    want = [k for k in F if not young or k in Y["spans"]]
    got = {x["span"]: x for x in v["rows"]}
    assert list(got) == want, (s, r.n, list(got))
    gaps, ins = [], ""
    for k in want:
        a, b, rest = F[k]["mix"]
        sg = np.sqrt(F[k]["h"] * (a * q["fast"] + b * q["medium"] + (1 - a - b) * q[rest]))
        for lv, z in zip(("lo80", "lo50", "mid", "hi50", "hi80"), F[k]["z"], strict=True):
            gaps.append(abs(np.log(got[k][lv] / c[r.t]) - z * sg))
        y = r["y" + k]
        if np.isfinite(y):
            ok = got[k]["lo80"] <= c[r.t] * np.exp(y) <= got[k]["hi80"]
            ins += "+" if ok else "-"
            inside, tot = inside + ok, tot + 1
        ps, us = got[k]["base_up"], (r["up" + k] / F[k]["h"] + 10 * F[k]["up"]) / (r["cnt" + k] / F[k]["h"] + 10)
        if ps is not None:
            gaps.append(0 if abs(ps - us) < 1e-3 else 9)
    worst = max(worst, max(gaps))
    m = got["1m"]
    print(f"{s[:-4]:9s} {r.t:%Y-%m-%d} n {int(r.n):4d} {next(iter(got.values()))['record'] == F['1d']['by'].get('young') and 'young' or '':5s} gap {max(gaps):.5f} 1m {m['lo80'] / v['price']:.2f} to {m['hi80'] / v['price']:.2f} held {ins}")
print("largest gap", round(worst, 6), "inside", inside, "of", tot)

rows = []
for s in sorted(p.sym.unique()):
    c = close(s[:-2])
    if c.index[-1] >= pd.Timestamp("2026-11-27", tz="UTC") and len(c) >= 30:
        v = live(c)
        rows += [{"s": s[:-6], "n": min(len(c), 1210), "span": x["span"], "lo": x["lo80"] / v["price"], "hi": x["hi80"] / v["price"], "mid": x["mid"] / v["price"], "held": x["record"]["held80"]} for x in v["rows"]]
t = pd.DataFrame(rows)
print("coins", t.s.nunique(), "low above price", int((t.lo >= 1).sum()), "high below price", int((t.hi <= 1).sum()), "mid off price", int((abs(t.mid - 1) > 1e-6).sum()))
for k in F:
    e = t[t.span == k]
    w = e.sort_values("hi").iloc[-1]
    print(k, "coins", len(e), "median", round(e.lo.median(), 2), round(e.hi.median(), 2), "95% hi", round(e.hi.quantile(.95), 2), "| widest", w.s, int(w.n), "days", round(w.lo, 4), round(w.hi, 1), "| hi over 10x", int((e.hi > 10).sum()), "over 50x", int((e.hi > 50).sum()))
print("swap still inside the page's window, raw file against the coin after the swap (30-day high, 1-year high, multiples of price):")
for s, day in (("STRAXUSDT", "2024-03-28"), ("FTTUSDT", "2023-09-22"), ("VIDTUSDT", "2022-11-09"), ("BNXUSDT", "2023-02-22"), ("QUICKUSDT", "2023-07-21")):
    c = close(s)
    at = min(c.index[-1], pd.Timestamp(day, tz="UTC") + pd.Timedelta(days=500))
    c = c[c.index <= at]
    a, b = live(c), live(c[c.index >= day])
    f = lambda v: {x["span"]: (round(x["lo80"] / v["price"], 2), round(x["hi80"] / v["price"], 2)) for x in v["rows"] if x["span"] in ("1m", "3m", "1y")}
    print(" ", s[:-4], at.date(), "raw", f(a), "split", f(b))
