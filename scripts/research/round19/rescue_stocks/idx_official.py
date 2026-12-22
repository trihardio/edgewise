"""data/panel_off.parquet: round 14's panel format from the exchange's own daily files (delisted stocks included), traded days only."""
import sys, numpy as np, pandas as pd
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parents[3] / "src"))
from edgewise.brief.data import official_panel
w = official_panel(); tr = w["raw_volume"].to_numpy() > 0; out = []
for k, c in dict(open="open", high="high", low="low", close="close", volume="raw_volume", raw="raw_close").items():
    x = w[c].where(tr); x.columns = [f"IDX:{s}" for s in x.columns]; x.index.name = "day"; x.columns.name = "sym"; out.append(x.stack().rename(k))
p = pd.concat(out, axis=1).dropna(subset=["close"]).reset_index(); p["day"] = pd.to_datetime(p.day).dt.tz_localize(None).dt.normalize()
print(p.shape, p.sym.nunique(), p.day.min(), p.day.max(), "zero/NaN open share by year", (p.open.isna() | (p.open <= 0)).groupby(p.day.dt.year).mean().round(3).to_dict()); p.to_parquet(HERE / "data/panel_off.parquet", index=False)
live = set(pd.read_parquet(HERE.parents[1] / "round14/w1_idx_bear/cache/panel.parquet", columns=["sym"]).sym.unique()); print("not in today's list:", len(set(p.sym) - live), sorted(set(p.sym) - live)[:40])
