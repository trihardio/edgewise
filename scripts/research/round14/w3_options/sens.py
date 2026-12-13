"""Sensitivity of finalist V36 (not new versions, not used for selection): pricing (regime-dependent k; IV level
-5% and +5%), and the F2 cut at the 40th and 60th percentile instead of the median (plateau check).
Run: .venv/bin/python -I sens.py -> out/sens_V36.csv
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

import run  # noqa: E402
import sim  # noqa: E402
from common import OUT  # noqa: E402

if __name__ == "__main__":
    feats = pd.read_csv(OUT / "features_m.csv", parse_dates=["t"])
    fr = feats[feats.t.dt.day_of_week == 4].copy()
    dvh = {c: sim.S[c]["dvol"] for c in run.COINS}
    q = []
    for r in fr.itertuples():  # trailing-365-day percentile of DVOL at each Friday 08:00 (history strictly before)
        h = dvh[r.coin]
        h = h[(h.index.hour == 8) & (h.index < r.t) & (h.index >= r.t - pd.Timedelta(days=365))]
        q.append(float((h < r.dvol).mean()) if len(h) >= 90 else np.nan)
    fr["pct"] = q
    fr = fr[fr.regime.isin(["bull", "bear", "mixed"])]
    rows = []
    cases = {"base": ("pooled", 1.0, 0.5), "regime_k": ("regime", 1.0, 0.5), "iv_minus5pct": ("pooled", 0.95, 0.5),
             "iv_plus5pct": ("pooled", 1.05, 0.5), "F2_at_40pct": ("pooled", 1.0, 0.4), "F2_at_60pct": ("pooled", 1.0, 0.6)}
    for name, (mode, ks, cut) in cases.items():
        sim.KMODE.update(mode=mode, kscale=ks)
        sel = fr[fr.pct >= cut]
        tr = []
        for r in sel.itertuples():
            x = sim.trade_m(r.coin, r.t, "IC", 0.30, 0.10, 7, "hold")
            if x and x["exit"] <= run.LAST:
                tr.append(x)
        t = pd.DataFrame(tr)
        for per, g in (("design", t[t.entry < run.SPLIT]), ("validation", t[t.entry >= run.SPLIT])):
            rows.append({"case": name, "period": per, "n": len(g), "win": round(100 * (g.R > 0).mean(), 1),
                         "meanR": round(g.R.mean(), 4), "PF": round(g.R[g.R > 0].sum() / -g.R[g.R <= 0].sum(), 2),
                         "BTC": round(g[g.coin == "BTC"].R.mean(), 4), "ETH": round(g[g.coin == "ETH"].R.mean(), 4)})
    sim.KMODE.update(mode="pooled", kscale=1.0)
    out = pd.DataFrame(rows)
    out.to_csv(OUT / "sens_V36.csv", index=False)
    print(out.to_string(index=False))
