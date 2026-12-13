"""Reconcile core.run_coin against a direct official-engine run (no gate, all months) and check causality of one signal."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np, pandas as pd
import core, h
from h import batch, engine, lib, specmod

def direct(fam, sym):
    f = core.FAM[fam]; name = f"BINANCE:{sym}.P"
    spec = specmod.load_spec(str(h.STRAT / f"{f['spec']}.yaml"))
    df = core.bars(fam, sym); out = []
    for seg in lib.segments(df, f["tf"], f["min_seg"]):
        seg = seg.copy(); seg.attrs["symbol"] = name
        pd_ = 1 if f["tf"] == "1d" else batch.bars_per_day(seg, "UTC")
        cap, soft = ((int(batch.MODES[f["mode"]][x]) * pd_ if batch.MODES[f["mode"]][x] else None) for x in ("cap_days", "soft_days"))
        s = batch.stock_spec(spec, f["mode"], name, cap, None, soft)
        out.append(engine.run(s, seg, name, costs=lib.costs(name)).trades)
    return pd.concat(out, ignore_index=True)

for fam, sym in (("ICT", "BTCUSDT"), ("ICT", "SOLUSDT"), ("DON1", "ETHUSDT"), ("CR", "SOLUSDT")):
    allm = {m for m in pd.period_range("2017-01", "2026-12", freq="M").strftime("%Y-%m")}
    mine = core.run_coin((fam, sym, allm, [{"id": "P0", "gate": {}, "ctrl": []}]))
    mine = mine[~mine.x2]
    d = direct(fam, sym)
    d = d[pd.to_datetime(d.entry_time, utc=True) <= core.LAST_BAR]
    ok = len(mine) == len(d) and np.allclose(mine["r"].to_numpy(float), d["r"].to_numpy(float))
    print(fam, sym, "mine", len(mine), "direct", len(d), "r sum", round(mine.r.sum(), 3), round(d.r.sum(), 3), "EQUAL" if ok else "DIFF")

# causality: truncate the data at a signal bar and recompute; the signal flags at that bar must not change
f = core.FAM["ICT"]; name = "BINANCE:ETHUSDT.P"
spec = specmod.load_spec(str(h.STRAT / "ict-sweep-cisd-poi-v2.yaml"))
seg = lib.segments(core.bars("ICT", "ETHUSDT"), "1h", 50)[0].copy(); seg.attrs["symbol"] = name
s = batch.stock_spec(spec, "intraday", name, 15 * 24, None, 5 * 24)
full = h._REAL_BUILD(s, seg)
hits = np.flatnonzero((full["long_entry"] | full["short_entry"]).to_numpy())
rng = np.random.default_rng(3)
bad = 0
for i in rng.choice(hits, 4, replace=False):
    t = seg.iloc[: i + 1].copy(); t.attrs["symbol"] = name
    tr = h._REAL_BUILD(s, t)
    same = bool(tr["long_entry"].iloc[-1]) == bool(full["long_entry"].iloc[i]) and bool(tr["short_entry"].iloc[-1]) == bool(full["short_entry"].iloc[i])
    bad += (not same)
    # the other bars too: a flag on a past bar may not depend on later data
    k = max(0, i - 200)
    same2 = (tr["long_entry"].iloc[k:].to_numpy() == full["long_entry"].iloc[k:i + 1].to_numpy()).all()
    bad += (not same2)
print("causality: signal bars checked 4, mismatches", bad)
# the gates read closed data only: ATR% at bar i from bars <= i; label of the last closed UTC day
a1 = core.atr_pct(seg); a2 = core.atr_pct(seg.iloc[:5000])
print("atr% prefix-stable:", bool(np.allclose(a1[:5000], a2, equal_nan=True)))
lab, fast = h.label_arrays(seg.index[:48], False)
print("label of first bars (day-1):", lab[0], fast[0], "| day of bar 30:", seg.index[30])
