"""Smaller questions: bad ticks in EURUSD and USDJPY, what blending alone gives, a same-day-blind direction score, IHSG against the exchange's stocks."""
import json

import numpy as np
import pandas as pd

import score as s

px, picks = s.prices(), json.loads((s.OUT / "markets_choice.json").read_text())


def gains(px, fam, sp, mix, k, base_k=0):
    h, step = s.H[sp][fam == "crypto"], {"1d": 1, "1w": 5, "1m": 5}.get(sp, 10)
    y0 = s.START.get(fam, 2013)
    d = s.table(px, fam, h, step)
    a = [s.ranges(d, z, h, step, kk, y0) for z, kk in ((s.size(d, h, mix), k), (pd.Series(1., d.index), base_k), (np.sqrt(h * d.fast), base_k))]
    ok = ((d.date.dt.year >= y0) & d.y.notna()).to_numpy() & np.isfinite(a[0][:, 0])
    y = d.y.to_numpy()[ok]
    L = [s.loss(y, q[ok]) for q in a]
    days = max(30, h * (1 if fam == "crypto" else 1.4))
    lo = [s.boot(d.date[ok], L[i] - L[0], days)[0] > 0 for i in (1, 2)]
    held = 100 * ((y >= a[0][ok, 0]) & (y <= a[0][ok, 4])).mean()
    per = {}
    for key in ("EURUSD", "USDJPY"):
        m = (d.key[ok] == key).to_numpy()
        if m.any():
            per[key] = round(100 * ((y >= a[0][ok, 0]) & (y <= a[0][ok, 4]))[m].mean(), 1)
    return [round(100 * (1 - L[0].mean() / v.mean()), 2) for v in L[1:]], lo, round(held, 1), per


print("A. baselines given the same family blending (k as chosen): gain over B0, B1, above noise, held")
for name, c in picks.items():
    f, sp = name.split(":")
    print(" ", name, *gains(px, f, sp, c["mix"], c["k"], c["k"])[:3])
print("B. EURUSD and USDJPY bad ticks blanked (2008-10-08, 2008-12-08)")
fixed = px.copy()
fixed.loc[pd.to_datetime(["2008-10-08", "2008-12-08"]), ["EURUSD", "USDJPY"]] = np.nan
for sp in s.H:
    c = picks[f"fx:{sp}"]
    print(" ", sp, "as is", gains(px, "fx", sp, c["mix"], c["k"]), "| fixed", gains(fixed, "fx", sp, c["mix"], c["k"]))
for k in ("EURUSD", "USDJPY"):
    a, b = (np.sqrt((np.log(p[k].dropna()).diff() ** 2).mean()) for p in (px, fixed))
    print("  all-history daily size", k, f"{100 * a:.3f}% to {100 * b:.3f}%")
