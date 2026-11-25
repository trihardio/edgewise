# ruff: noqa  (exploratory research script, kept as the record of what was tested; see RESEARCH_LOG.md)
import warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from edgewise.brief import data, signals
IS_START, IS_END = "2022-06-01", "2025-05-31"   # in-sample; OOS = after IS_END, untouched until rules are frozen
def load():
    p = data.panel()
    uni = pd.DataFrame(data.universe()).set_index("ticker")
    shares = (uni["market_cap"] / p["close"].ffill().iloc[-1]).replace([np.inf, -np.inf], np.nan)
    f = signals.features(p, shares)
    o, h, l, c = p["open"], p["high"], p["low"], p["close"]
    lab = {"gap1": o.shift(-1) / c - 1, "o2c1": c.shift(-1) / o.shift(-1) - 1, "c2c1": c.shift(-1) / c - 1,
           "o2h1": h.shift(-1) / o.shift(-1) - 1, "o2l1": l.shift(-1) / o.shift(-1) - 1,
           "sw3": c.shift(-3) / o.shift(-1) - 1, "sw5": c.shift(-5) / o.shift(-1) - 1, "sw10": c.shift(-10) / o.shift(-1) - 1}
    return p, f, lab
def is_mask(idx): return (idx >= IS_START) & (idx <= IS_END)
