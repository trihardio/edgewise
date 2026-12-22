"""Wiring check: phase2.run_f1 / run_f4 on BTC 2021-01..03 (frames passed in) against this round's trade files."""
from __future__ import annotations

import numpy as np
import pandas as pd

import f1lib
import phase2

S, E = pd.Timestamp("2021-01-01", tz="UTC"), pd.Timestamp("2021-04-01", tz="UTC")
bars = pd.read_parquet(f1lib.R13 / "perp_1m" / "BTCUSDT.parquet", columns=["open", "high", "low", "close", "quote_volume"])
bars = bars[(bars.index >= S - pd.Timedelta(days=20)) & (bars.index < E + pd.Timedelta(days=2))]
fund = {"BTCUSDT": f1lib.load_funding("BTCUSDT")}
reg = f1lib.regimes()

t = phase2.run_f1(phase2.load_params("F1_V01"), {"BTCUSDT": bars}, S, E, fund, reg)
ref = pd.read_parquet(f1lib.HERE / "out" / "f1" / "V01_k1.parquet")
ref = ref[(ref.sym == "BTCUSDT") & (ref.time >= S) & (ref.time < E)]
m = t.merge(ref, on=["time", "side"], suffixes=("", "_ref"))
print("F1 V01: phase2", len(t), "reference", len(ref), "matched", len(m),
      "max |R diff|", float(np.abs(m.R - m.R_ref).max()) if len(m) else None)
assert len(t) == len(ref) == len(m) and np.allclose(m.R, m.R_ref), "run_f1 must reproduce V01"

t4 = phase2.run_f4(phase2.load_params("F4_V44"), {"BTCUSDT": bars}, S, E, fund, reg)
r4 = pd.read_parquet(f1lib.HERE / "out" / "f4" / "V44_k1.parquet")
r4 = r4[(r4.sym == "BTCUSDT") & (r4.time >= S) & (r4.time < E)]
m4 = t4.merge(r4, on=["time", "side"], suffixes=("", "_ref"))
print("F4 V44: phase2", len(t4), "reference", len(r4), "matched", len(m4), "(w rounded to 3 decimals: small differences expected)")
assert len(m4) >= 0.9 * len(r4)
print("ok")
