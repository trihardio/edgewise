"""Descriptive, design windows only: on the same parent signals, does the L limit (0.5 ATR lower) fill the losers?
Parent R on signals whose L order filled vs did not fill."""
import json
import warnings

import pandas as pd

warnings.filterwarnings("ignore")
import run  # noqa: E402
from data import OUT  # noqa: E402

out = {}
for src, w in (("live", "A"), ("kaggle", "B")):
    run.load(src)
    sigs = run.parent_signals(src, (w,))
    for name in run.STRATS:
        p = run.parent_rows(src, sigs, name, "P", w)
        lim = run.parent_rows(src, sigs, name, "L", w)
        if p.empty or lim.empty:
            continue
        m = p.merge(lim[["symbol", "i", "filled"]].rename(columns={"filled": "L_filled"}), on=["symbol", "i"], how="inner")
        g = m.groupby("L_filled")["R"].agg(["count", "mean"]).round(3)
        out[f"{name}|{w}"] = {str(k): v for k, v in g.to_dict("index").items()}
        print(name, w, out[f"{name}|{w}"], flush=True)
(OUT / "design" / "adverse_selection.json").write_text(json.dumps(out, indent=1))
