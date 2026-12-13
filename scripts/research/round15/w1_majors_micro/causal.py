"""Causality test (BRIEF method 2): for 3 design signals per family, recompute the features from bars stamped < D
and metrics stamped <= D-5 only, and compare with the full-data row used by the signal. Writes out/causal.json."""
import json

import numpy as np
import pandas as pd

import fam
import lib
import versions

COLS = ["c", "ret30", "ret60", "atr", "zoi30", "zoi60", "zsh30", "zsh60", "rng_hi", "rng_lo", "c_prev5", "oi_ok"]
res = []
sym = "BTCUSDT"
df = pd.read_parquet(lib.R13 / "perp_1m" / f"{sym}.parquet")
df = df[(df["quote_volume"] > 0) & (df.index < lib.DESIGN_END)]
m = lib.load_metrics(sym)
for fm in ("F1", "F2", "F3c", "F3f"):
    v = next(x for x in versions.ROUND1 if x["fam"] == fm)
    D = fam.signals(sym, v, "design")
    pick = D[np.linspace(len(D) // 4, len(D) - 1, 3).astype(int)]
    for d in pick:
        end = lib.ts(d)
        lo = end - pd.Timedelta("45D")                     # enough history for the 30-day scales
        Ft = lib.features(df[df.index >= lo], m[m.index >= lo], end=end)
        a = fam.F(sym).loc[end, COLS]
        b = Ft.loc[end, COLS]
        diff = {c: (float(a[c]), float(b[c])) for c in COLS
                if not (pd.isna(a[c]) and pd.isna(b[c])) and (pd.isna(a[c]) or pd.isna(b[c])
                or abs(float(a[c]) - float(b[c])) > 1e-5 * max(1, abs(float(a[c]))))}
        res.append({"fam": fm, "D": str(end), "differs": diff, "signal_full": bool(fam.mask(fam.F(sym).loc[[end]], v).iloc[0]),
                    "signal_truncated": bool(fam.mask(Ft.loc[[end]], v).iloc[0])})
(lib.OUT / "causal.json").write_text(json.dumps(res, indent=1))
for r in res:
    print(r["fam"], r["D"], "signal full/trunc", r["signal_full"], r["signal_truncated"], "differs:", list(r["differs"])[:6])
