import numpy as np, pandas as pd
from pathlib import Path
H = Path(__file__).resolve().parent; f = pd.read_parquet(H.parent / "picks_commodities/data/funds.parquet"); f = f[f.index >= "2023-06-01"]; M19 = H.parents[1] / "round19/macro/data"
print("fund: share of flat closes / zero-volume days / worst day, best day since April 2024, days with a price")
for t in "USO UGA UNG GLD SLV PPLT PALL CPER CORN WEAT SOYB CANE COPA.L COFF.L COCO.L COTN.L CATL.L HOGS.L SUGA.L HEAT.L CRUD.L NGAS.L CORN.L WEAT.L SOYB.L SOYO.L".split():
    c, v = f[f"{t}|Close"]["2024-04":].dropna(), f[f"{t}|Volume"]["2024-04":]; r = c.pct_change(); print(f"{t:7s} {(r == 0).mean():.3f} {(v.fillna(0) == 0).mean():.3f} {r.min():.3f} {r.max():.3f} {len(c)} last {c.index[-1].date()}", end=" ; ")
print(); x = pd.read_parquet(M19 / "x_front.parquet"); d = pd.read_parquet(M19 / "x_def.parquet"); print("fronts", x.shape, x.index[-1], list(x.columns)); print(pd.read_csv(M19 / "x_def_names.csv").to_string(header=False)[:900])
m = pd.read_csv(M19 / "meta.csv").set_index("i"); import w_panel; print(m.loc[w_panel.N, ["costbp", "ryr"]].round(1).T.to_string())
