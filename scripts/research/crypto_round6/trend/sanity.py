"""Bar sanity (memory bar-sanity-before-backtest) for the coins this search uses, cut bars only, plus PIT members."""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parent))
import json
import common as C
import pandas as pd

m40, m100 = C.members(40), C.members(100)
ev40, ev100 = C.ever(m40), C.ever(m100)
print("months", len(m40), "ever top40", len(ev40), "ever top100", len(ev100))
# consistency with the shared cache for months <= 2024-06 (lists only, months after the cut are not read)
old = json.loads((C.pit.CACHE / "pit_top40.json").read_text())
same = sum(old.get(k) == v for k, v in m40.items())
print("top40 months identical to shared cache (<=2024-06):", same, "/", len(m40))
rows = []
for s in ev100:
    d = C.safe_load(s, "1d")
    if d is None or d.empty:
        continue
    px0 = (d[["open", "high", "low", "close"]].fillna(0) <= 0).any(axis=1)
    gap = pd.Series(d.index).diff().gt(pd.Timedelta("1D")).to_numpy()
    rows.append(pd.DataFrame({"year": d.index.year, "flat": (d.high == d.low).to_numpy(), "o0": (d.open <= 0).to_numpy(),
                              "oc": (d.open == d.close).to_numpy(), "px0": px0.to_numpy(), "v0": (d.volume <= 0).to_numpy(),
                              "gap": gap, "sym": s}))
a = pd.concat(rows)
g = a.groupby("year")
tab = pd.DataFrame({"pairs": g.sym.nunique(), "bars": g.size(), "flat%": (100 * g.flat.mean()).round(3),
                    "open0": g.o0.sum(), "o=c%": (100 * g.oc.mean()).round(2), "px0": g.px0.sum(),
                    "vol0%": (100 * g.v0.mean()).round(3), "gaps": g.gap.sum()})
print(tab.to_string())
print("max date", a.shape, max(C.safe_load(s, "1d").index.max() for s in ev100[:50]))
