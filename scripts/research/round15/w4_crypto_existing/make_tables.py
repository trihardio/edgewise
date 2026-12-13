"""out/versions.md: one row per counted version (design / validation: trades, win%/break-even win%, mean R, 2x, PF, b5)."""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np, pandas as pd
import an, h

rows = []   # (id, strategy, change, how, design cell, validation cell, per-year, note)

def add(i, strat, change, how, t, note="", boot=True):
    if t is None or t.empty or (~t.x2).sum() == 0:
        rows.append((i, strat, change, how, "0 trades", "0 trades", "", note)); return
    cd, cv = an.cell(t[t.split == "design"], boot=boot), an.cell(t[t.split == "validation"], boot=boot)
    t1 = t[~t.x2]
    v = t1[t1.split == "validation"].groupby("year")["R"].agg(["count", "mean"])
    yr = "; ".join(f"{int(y)}: {int(r['count'])}, {r['mean']:+.3f}" for y, r in v.iterrows())
    rows.append((i, strat, change, how, an.fmt(cd), an.fmt(cv), yr, note))

def load(fam, tag, ver, intr):
    t, ctr = an.r_cols(an.load(fam, tag, ver), intr)
    return t, ctr

# ICT v2
t0, _ = load("ICT", "p0", "P0", True)
add("I0", "ICT v2 managed", "unchanged parent", "engine", t0, "565 coins in the PIT top 100 over time")
for i, ch in (("I1", "G_reg (shared label)"), ("I2", "G_fast (fast-bear)"), ("I4", "G_tod (6h UTC blocks)"), ("I5", "G_all")):
    add(i, "ICT v2 managed", ch, "no design-positive state: side off", None, "design chose nothing")
t3, _ = load("ICT", "i3", "I3", True)
add("I3", "ICT v2 managed", "ATR% >= 3x round-trip cost", "engine", t3, "removes 10.8% of trades")
t0["mult"] = t0.sig_atrp / t0.symbol.map(lambda q: h.RT_COST[h.tier(q)])
for m, i in ((6, "I6a"), (12, "I6b"), (20, "I6c")):
    add(i, "ICT v2 managed", f"ATR% >= {m}x cost (post-filter of parent trades)", "post-filter", t0[t0["mult"] >= m], "I6c = engine run I6" if m == 20 else "", boot=False)
t6, _ = load("ICT", "i6", "I6", True)
add("I6c-engine", "ICT v2 managed", "ATR% >= 20x cost", "engine", t6, "chosen on design among 6/12/20")
for fam, i, v in (("ICT3", "I8", "v3"), ("ICT4", "I9", "v4"), ("ICT5", "I10", "v5")):
    t, _ = load(fam, "p0", "P0", True)
    add(i, f"ICT {v}", "unchanged parent", "engine", t)
for ver, i, ch in (("I11", "I11", "time stop 24 bars (from 48)"), ("I12", "I12", "time stop 12 bars")):
    tt, _ = load("ICT", "ts", ver, True)
    add(i, "ICT v2 managed", ch, "engine", tt)
t7, _ = load("ICT5", "i7", "I7", True)
add("I7", "ICT v5", "short in shared mixed only (the one design-positive cell)", "engine", t7)
# daily
G = {f: json.load(open(h.OUT / f"gates-{f}.json")) for f in ("DON1", "DON3", "CR", "SQZ")}
names = {"DON1": ("D", "Donchian v1"), "DON3": ("E", "Donchian v3"), "CR": ("C", "Crash Rebound v2"), "SQZ": ("Q", "Squeeze")}
for fam, (p, nm) in names.items():
    t, _ = load(fam, "p0", "P0", False)
    add(f"{p}0", nm, "unchanged parent", "engine", t)
    t1 = t[~t.x2]
    for k, key, ch in (("r", "reg", "G_reg"), ("f", "fast", "G_fast")):
        keep = t.apply(lambda r: (r["lab"] if key == "reg" else r["fast"]) in G[fam][key][r["side"]], axis=1)
        rem = 1 - keep[~t.x2].mean()
        sel = {kk: vv for kk, vv in G[fam][key].items() if kk == "long"}
        if fam == "CR" and key == "reg":
            tt, _ = load("CR", "c1", "C1", False)
            add("C1", nm, f"G_reg: states {G[fam][key]['long']} only (bull off)", "engine", tt, f"removes {rem:.1%} of parent trades")
        else:
            add(f"{p}{k}", nm, f"{ch}: keep {G[fam][key]['long']}", "post-filter", t[keep], f"removes {rem:.1%} of parent trades (no-op under the 5% rule)", boot=False)
# round 2: "best design state" (Addendum 1b): the one shared-label state with the highest design mean R (n >= 30)
for fam, (p_, nm) in names.items():
    t, _ = load(fam, "p0", "P0", False)
    d = t[(t.split == "design") & (~t.x2)]
    g = d.groupby("lab").R.agg(["count", "mean"]); g = g[g["count"] >= 30]
    best = g["mean"].idxmax()
    if fam == "CR":
        tt, _ = load("CR", "c2", "C2", False)
        add("C2", nm, f"best design state only ({best})", "engine", tt)
    else:
        add(f"{p_}3", nm, f"best design state only ({best})", "post-filter", t[t["lab"] == best], boot=False)
out = ["| id | strategy | change | how | design | validation | validation per year (trades, mean R) | note |", "|---|---|---|---|---|---|---|---|"]
out += [f"| {a} | {b} | {c} | {d} | {e} | {f} | {g} | {n} |" for a, b, c, d, e, f, g, n in rows]
(h.OUT / "versions.md").write_text("\n".join(out))
print(len(rows), "rows written")
