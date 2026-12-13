"""The exact DSL line for the Crash Rebound v2 bear+mixed gate, checked against the engine gate on real coins:
signals of (parent + the rule) must equal parent signals AND (shared label in bear, mixed) on every bar."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np, pandas as pd, yaml
import core, h
from h import batch, lib, specmod

RULE = "btc('close <= sma(close, 200) or sma(close, 50) <= sma(close, 200)')"
raw = yaml.safe_load((h.STRAT / "crypto-crash-rebound-v2.yaml").read_text())
raw["long"]["rules"] = [*raw["long"]["rules"], RULE]
child = h.spec_with(raw, "cr_child")
parent = specmod.load_spec(str(h.STRAT / "crypto-crash-rebound-v2.yaml"))
bad = tot = 0
for sym in sorted(core.members("CR"))[::12][:40]:
    df = core.bars("CR", sym)
    for seg in lib.segments(df, "1d", 40):
        seg = seg.copy(); seg.attrs["symbol"] = f"BINANCE:{sym}.P"
        sp = batch.stock_spec(parent, "swing", seg.attrs["symbol"], 126, None, 105)
        sc = batch.stock_spec(child, "swing", seg.attrs["symbol"], 126, None, 105)
        a, b = h._REAL_BUILD(sp, seg)["long_entry"].to_numpy(bool), h._REAL_BUILD(sc, seg)["long_entry"].to_numpy(bool)
        lab, _ = h.label_arrays(seg.index, True)
        want = a & np.isin(lab, ["bear", "mixed"])
        tot += int(a.sum()); bad += int((b != want).sum())
print("parent signals", tot, "mismatching bars between DSL gate and engine mask:", bad)
