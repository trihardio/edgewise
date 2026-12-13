"""Causality test (PREREG hard checks): recompute F1 and F2 features with every bar after the signal bar removed
(15m coin and BTC bars to the signal bar; 1h bars only for hours closed by the signal bar's close) and require the
same feature values and the same signal at the signal bar. Prints PASS/FAIL per case."""
from __future__ import annotations

import numpy as np
import pandas as pd

import common as C
import fam15 as F

COLS = ["r", "sd", "rb", "sdb", "rb4", "vz", "tau", "cl", "up_x", "dn_x", "beta", "valid"]


def case(sym: str, kind: str) -> str:
    d, f, _ = F.prepare(sym)
    if kind == "F1":
        idx, side, _ = F.f1_signals(f, d, 4, 0.006)
    else:
        idx, side, _, _ = F.f2_signals(f, d, "c")
    i0 = idx[len(idx) // 2]
    T = d.index[i0]
    raw15, raw1h = C._raw15, C.load1h
    cut1h = T + pd.Timedelta("15min") - pd.Timedelta("1h")
    C._raw15 = lambda s: (lambda x: None if x is None else x[x.index <= T])(raw15(s))
    C.load1h = lambda s: (lambda x: None if x is None else x[x.index <= cut1h])(raw1h(s))
    C.btc15.cache_clear()
    C.btc1h.cache_clear()
    try:
        d2, f2, _ = F.prepare(sym)
        if kind == "F1":
            idx2, side2, _ = F.f1_signals(f2, d2, 4, 0.006)
        else:
            idx2, side2, _, _ = F.f2_signals(f2, d2, "c")
    finally:
        C._raw15, C.load1h = raw15, raw1h
        C.btc15.cache_clear()
        C.btc1h.cache_clear()
    a = f.loc[T, COLS].astype(float).to_numpy()
    b = f2.loc[T, COLS].astype(float).to_numpy()
    same = np.allclose(a, b, rtol=1e-9, atol=1e-12, equal_nan=True)
    fired = T in d2.index[idx2]
    return f"{kind} {sym} {T}: features equal={same}, signal fires on truncated data={fired} -> {'PASS' if same and fired else 'FAIL'}"


if __name__ == "__main__":
    out = [case("SOLUSDT", "F1"), case("SOLUSDT", "F2")]
    print("\n".join(out))
    (C.OUT / "causality.txt").write_text("\n".join(out) + "\n")
