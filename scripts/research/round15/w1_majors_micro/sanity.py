"""Data sanity (BRIEF: flat bars, zero opens, gaps by year) and the timing of the metrics stamp.

Writes out/sanity.json.  .venv/bin/python -I scripts/research/round15/w1_majors_micro/sanity.py
"""
from __future__ import annotations

import json

import numpy as np
import pandas as pd

import lib

out = {}
for sym in lib.SYMS:
    d = pd.read_parquet(lib.R13 / "perp_1m" / f"{sym}.parquet")
    y = d.index.year
    full = pd.date_range(d.index.min(), d.index.max(), freq="1min")
    miss = full.difference(d.index)
    out[f"bars_{sym}"] = {int(k): {"rows": int((y == k).sum()), "zero_qv": int(((d.quote_volume <= 0) & (y == k)).sum()),
                                   "flat": int(((d.high == d.low) & (y == k)).sum()),
                                   "zero_open": int(((d.open <= 0) & (y == k)).sum()),
                                   "tb_gt_qv": int(((d.tb_quote > d.quote_volume * 1.000001) & (y == k)).sum()),
                                   "missing_min": int((miss.year == k).sum())} for k in sorted(set(y))}
    m = lib.load_metrics(sym)
    my = m.index.year
    fullm = pd.date_range(m.index.min(), m.index.max(), freq="5min")
    missm = fullm.difference(m.index)
    out[f"metrics_{sym}"] = {int(k): {"rows": int((my == k).sum()), "missing_5m": int((missm.year == k).sum()),
                                      "oi_nan_or_0": int(((m.oi.isna()) | (m.oi <= 0))[my == k].sum()),
                                      "abs_5m_oi_change_gt_10pct": int((m.oi.pct_change().abs() > 0.10)[my == k].sum())}
                             for k in sorted(set(my))}
    # timing: which 5-minute price window does the change between rows T-5 and T match best?
    c5 = d["close"].resample("5min", label="left", closed="left").last()
    r = np.log(c5).diff()                       # r at label L = move over [L-5+.., L+5) close-to-close: bar L's own 5 min
    doi = np.log(m.oi).diff()                   # doi at T = OI(T) - OI(T-5)
    j = pd.concat({"doi": doi, "r_prev": r.shift(1), "r_same_block_starting_T-5": r.shift(1), "r_block_T": r,
                   "r_block_T+5": r.shift(-1)}, axis=1).dropna()
    j = j[j.index < "2023-01-01"]
    a = j["doi"].abs()
    out[f"timing_{sym}"] = {
        "corr_|dOI(T-5..T)|_with_|ret block [T-5,T)|": float(a.corr(j["r_prev"].abs())),
        "corr_with_|ret block [T,T+5)|": float(a.corr(j["r_block_T"].abs())),
        "corr_with_|ret block [T+5,T+10)|": float(a.corr(j["r_block_T+5"].abs())),
        "signed_corr_prev": float(j["doi"].corr(j["r_prev"])), "signed_corr_T": float(j["doi"].corr(j["r_block_T"]))}
# BTC: shared cache (to 2026-10-31) against this folder's fetch (from 2026-11-01): continuity at the seam
m = lib.load_metrics("BTCUSDT")
seam = m.loc["2026-10-31 23:40":"2026-11-01 00:20", "oi"]
out["btc_seam_oi"] = {str(k): float(v) for k, v in seam.items()}
(lib.OUT / "sanity.json").write_text(json.dumps(out, indent=1))
for k, v in out.items():
    if k.startswith("timing"):
        print(k, {kk: round(vv, 3) for kk, vv in v.items()})
for sym in lib.SYMS:
    b = out[f"bars_{sym}"]
    print(sym, "bars missing_min by yr", {k: v["missing_min"] for k, v in b.items()}, "flat", sum(v["flat"] for v in b.values()),
          "tb>qv", sum(v["tb_gt_qv"] for v in b.values()))
    mm = out[f"metrics_{sym}"]
    print(sym, "metrics missing_5m by yr", {k: v["missing_5m"] for k, v in mm.items()}, "oi bad", sum(v["oi_nan_or_0"] for v in mm.values()),
          "jumps>10%", {k: v["abs_5m_oi_change_gt_10pct"] for k, v in mm.items()})
print("seam", list(out["btc_seam_oi"].values()))
