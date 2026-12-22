"""Simulator proof and causality (PREREG "Causality", BRIEF method items 2 and 9).

1. im.py with the trail off must equal sim.run on the same market entries held to 16:00 (stop far away).
2. Truncation: for sampled design signals of each family, the bars are cut at the decision bar (IM: one bar later with
   that bar's high/low/close/volume scrambled), the grid rebuilt, the signal recomputed; it must come back unchanged.
Writes proof.json.
"""

from __future__ import annotations

import datetime as dt
import json

import numpy as np
import pandas as pd

import common as C
import fams as F
import im as IM
import versions as V

OUT = C.HERE / "proof.json"
res = {}

# ── 1. reconciliation of im.py against sim.run ────────────────────
f = V.split_filter("design", lambda inst, d: C.grid(inst)["days"][d].year == 2019)
a = IM.run("NQ", step=30, trail=False, day_filter=f)
sigs = []
g = C.grid("NQ")
for x in a.itertuples():
    i = int(g["P"][x.day, x.check - 1])
    far = x.dec_close - x.side * 1e6
    sigs.append(C.sim.Signal(i=i, side=int(x.side), kind="market", level=np.nan, stop=far, target=np.nan,
                             flat_by=C.at("NQ", x.day, "16:00")))
b = C.run("NQ", sigs)
m = min(len(a), len(b))
same_entry = np.allclose(a.entry.to_numpy()[:m], b.entry.to_numpy()[:m])
same_exit = np.allclose(a.exit.to_numpy()[:m], b.exit.to_numpy()[:m])
pnl_a = (a.r * a.risk).to_numpy()[:m]
pnl_b = (b.r * b.risk).to_numpy()[:m]
res["im_vs_sim"] = dict(trades_im=len(a), trades_sim=len(b), same_entry=bool(same_entry), same_exit=bool(same_exit),
                        max_abs_pnl_diff_pts=float(np.max(np.abs(pnl_a - pnl_b))) if m else None)


# ── 2. truncation ───────────────────────────────────────────────
def with_truncated(insts_cut: dict, fn):
    """Runs fn() with C.bars returning bars cut at the given UTC times; restores the caches after."""
    orig = {k: C.bars(k) for k in ("NQ", "ES")}
    C.grid.cache_clear()
    real_bars = C.bars

    def cut_bars(inst):
        d = orig[inst]
        if inst in insts_cut:
            t, scramble = insts_cut[inst]
            d = d[d.index <= t].copy()
            if scramble:
                d.iloc[-1, d.columns.get_indexer(["high", "low", "close", "volume"])] = [
                    d.open.iloc[-1] + 500, d.open.iloc[-1] - 500, d.open.iloc[-1] - 400, 1e9]
        return d
    C.bars = cut_bars
    try:
        return fn()
    finally:
        C.bars = real_bars
        C.grid.cache_clear()


def day_only(day):
    def f(inst, d):
        return C.grid(inst)["days"][d] == day
    return f


def force_tradable(inst, day):
    g = C.grid(inst)
    j = g["days"].get_indexer([day])[0]
    g["tradable"][j] = True


def key(s):
    return (s.i, s.side, s.kind, round(s.level, 4) if not np.isnan(s.level) else None, round(s.stop, 4),
            round(s.target, 4) if not np.isnan(s.target) else None)


rng = np.random.default_rng(3)
gens = {
    "P2": ("NQ", lambda i, f: F.powell(i, "E1", True, day_filter=f)),
    "P4": ("NQ", lambda i, f: F.powell(i, "E3", True, day_filter=f)),
    "S2": ("NQ", lambda i, f: F.silver_bullet(i, ("03:00", "10:00", "14:00"), "1m", day_filter=f)),
    "S3": ("NQ", lambda i, f: F.silver_bullet(i, ("10:00",), "5m", day_filter=f)),
    "O1": ("ES", lambda i, f: F.orb(i, 5, "A", f)),
    "O7": ("NQ", lambda i, f: F.orb(i, 15, "B", f)),
    "M2": ("NQ", lambda i, f: F.mim(i, "M2", f)),
    "M3": ("ES", lambda i, f: F.mim(i, "M3", f)),
}
trunc = {}
for name, (inst, gen) in gens.items():
    yr = V.split_filter("design", lambda ins, d: C.grid(ins)["days"][d].year == 2021)
    full = gen(inst, yr)
    ok, n = 0, 0
    bt = C.bars(inst).index
    for s in [full[k] for k in rng.choice(len(full), size=min(4, len(full)), replace=False)]:
        t = bt[s.i]
        day = t.tz_convert(C.NY).date()
        cut = {inst: (t, False)}
        if name.startswith("P"):
            cut["ES"] = (t, False)

        def again():
            force_tradable(inst, day)
            return gen(inst, day_only(day))
        got = with_truncated(cut, again)
        n += 1
        hit = any(key(x) == key(s) for x in got)
        ok += hit
        if not hit:
            res.setdefault("trunc_fail", []).append(dict(v=name, t=str(t), want=str(key(s)),
                                                          got=[str(key(x)) for x in got]))
    trunc[name] = f"{ok}/{n}"

# IM: decision at check m uses bars up to m-1; the fill bar is scrambled except its open
fi = V.split_filter("design", lambda ins, d: C.grid(ins)["days"][d].year == 2020)
ref = IM.run("NQ", step=30, day_filter=fi)
ok = n = 0
for x in ref.sample(4, random_state=1).itertuples():
    t = pd.Timestamp(x.entry_t)
    day = t.tz_convert(C.NY).date()

    def again():
        force_tradable("NQ", day)
        g = C.grid("NQ")
        d = g["days"].get_indexer([day])[0]
        return IM.run("NQ", step=30, day_filter=lambda i, dd: dd == d)
    got = with_truncated({"NQ": (t, True)}, again)
    n += 1
    ok += bool(len(got) and ((got.entry_t == x.entry_t) & (got.side == x.side)).any())
trunc["I1"] = f"{ok}/{n}"
res["truncation"] = trunc
OUT.write_text(json.dumps(res, indent=1, default=str))
print(json.dumps(res, default=str))
_ = dt
