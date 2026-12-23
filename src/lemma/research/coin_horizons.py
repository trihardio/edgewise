"""What the forecast of one coin (brief/horizons.py) needs beyond a market's: a stand-in for a short history and a record by
volatility. The study is scripts/research/horizons/coins.py; its numbers are in config/horizons/coin.json.

    parts(x, var, w)       the shared variance parts, with the gaps of a coin under 120 days filled
    inputs(close, coins)   family, parts and record key for `horizons.view`
"""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd

from lemma.brief import horizons as hz

LOOK = 1210  # closed daily bars the Coin analysis page loads (coin.BARS x 1.1); the study cuts every coin to this
YOUNG = 120  # days before hz.parts has its long-run parts
LONG = ["medium", "slow", "all"]


def parts(x: pd.Series, var: float = 0.0, w: float = 0.0) -> pd.DataFrame:
    """hz.parts; before day YOUNG the longer parts are the coin's own average daily variance, blended with the usual coin's
    `var` as if that were `w` more days."""
    p, n = hz.parts(x), np.arange(1, len(x) + 1)
    own = (x.diff() ** 2).expanding(20).mean()
    fill = (own * n + var * w) / (n + w)
    return p.assign(**{c: p[c].where(p[c].notna() & (n >= YOUNG if w else True), fill) for c in LONG})


def inputs(close: pd.Series, coins: dict[str, Any]) -> dict[str, Any]:
    """`coins`: coin.json. Returns `family`, `p` and `key` for horizons.view. A coin under YOUNG days keeps only the spans whose
    range held for coins that young."""
    x, y, fam = hz.level(close), coins["young"], coins["families"]["coin"]
    p = parts(x, y["var"], y["w"])
    if len(x) < YOUNG:
        return {"family": {**fam, "spans": {s: fam["spans"][s] for s in y["spans"]}}, "p": p, "key": "young"}
    vol = float(np.sqrt(p["slow"].iloc[-1]))
    return {"family": fam, "p": p, "key": "calm" if vol < coins["vol_edges"][0] else "usual" if vol < coins["vol_edges"][1] else "wild"}
