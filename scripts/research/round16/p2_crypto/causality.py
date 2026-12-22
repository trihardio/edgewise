"""Truncation causality test: 20 random signals per strategy; every bar after the decision bar is replaced by garbage
(random prices and volumes), the rule's inputs are recomputed, and the signal must be unchanged.
X1: close, UB, LB, VWAP, sigma and the long / short entry flags at the decision bar.
X2: the signal flag and the stop distance on the signal day.
  python causality.py <trades.parquet x1> <trades.parquet x2>
"""
from __future__ import annotations

import json
import sys

import numpy as np
import pandas as pd

import core
import lib
import x1
import x2


def x1_check(t: pd.DataFrame, n: int = 20, seed: int = 7) -> list[dict]:
    rows = core.coins().set_index("symbol")
    rng = np.random.default_rng(seed)
    out = []
    for r in t.sample(n, random_state=seed).itertuples():
        info = rows.loc[r.sym]
        df = lib.bars(info["exchange"], r.sym, "15m", info.get("last_traded_bar"), info.get("first_traded_bar"))
        cn = x1.Coin(r.sym, df, 15, 0.0005, 0.0002, None, None)
        v = x1.Ver(name="t")
        g = r.day * cn.bpd + r.j                      # decision bar (global)
        a = x1.session(cn, 0, 96, v.look)
        for arr in ("o", "h", "l", "c", "qv"):
            x = getattr(cn, arr).copy()
            x[g + 1:] = rng.uniform(0.1, 10.0, len(x) - g - 1) * np.nanmedian(x[:g + 1])
            setattr(cn, arr, x)
        cn.tpv = (cn.h + cn.l + cn.c) / 3.0 * cn.qv
        b = x1.session(cn, 0, 96, v.look)
        same = all(np.isclose(a[i][r.day, r.j], b[i][r.day, r.j], equal_nan=True) for i in (2, 3, 4, 5, 6))
        out.append({"sym": r.sym, "day": int(r.day), "j": int(r.j), "unchanged": bool(same)})
    return out


def x2_check(t: pd.DataFrame, n: int = 20, seed: int = 7) -> list[dict]:
    rows = core.coins().set_index("symbol")
    rng = np.random.default_rng(seed)
    out = []
    for r in t.sample(min(n, len(t)), random_state=seed).itertuples():
        info = rows.loc[r.sym].to_dict()
        info["symbol"] = r.sym
        lst, _ = core.listing_day(info)
        d = x2.daily(lib.bars(info["exchange"], r.sym, "1h", info.get("last_traded_bar"), info.get("first_traded_bar")))
        i = d.index.get_loc(r.sig_day)
        s0, d0, _ = x2.signals(d, lst, x2.P())
        g = d.copy()
        for col in ("open", "high", "low", "close", "quote_volume"):
            g.iloc[i + 1:, g.columns.get_loc(col)] = rng.uniform(0.1, 10.0, len(g) - i - 1) * float(d[col].iloc[i])
        s1, d1, _ = x2.signals(g, lst, x2.P())
        out.append({"sym": r.sym, "sig_day": str(r.sig_day), "unchanged": bool(s0[i] == s1[i] and np.isclose(d0[i], d1[i]))})
    return out


if __name__ == "__main__":
    a = x1_check(pd.read_parquet(sys.argv[1]))
    b = x2_check(pd.read_parquet(sys.argv[2]))
    res = {"x1_unchanged": sum(x["unchanged"] for x in a), "x1_n": len(a),
           "x2_unchanged": sum(x["unchanged"] for x in b), "x2_n": len(b), "x1": a, "x2": b}
    (lib.HERE / "out" / "causality.json").write_text(json.dumps(res, indent=1))
    print({k: res[k] for k in ("x1_unchanged", "x1_n", "x2_unchanged", "x2_n")})
