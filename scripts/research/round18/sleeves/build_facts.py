"""Daily facts from 1h bars, premium, positioning. build_facts.py design|full  (full only for the sealed script).

Each file: days x coins, stamped with the UTC day the hours belong to, so a value is known at that day's 24:00.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
R16 = ROOT / "scripts/research/round16/p2_data"
sys.path.insert(0, str(R16))
import panel  # noqa: E402

mode = sys.argv[1]
SEAL = pd.Timestamp("2024-01-01", tz="UTC") if mode == "design" else pd.Timestamp("2026-12-01", tz="UTC")
out = HERE / "cache" / f"facts_{mode}"
out.mkdir(exist_ok=True)
u = panel.universe()
u = u.assign(key=u.exchange + ":" + u.symbol).set_index("key")
cols = pd.read_parquet(ROOT / "scripts/research/round17/data/close.parquet").pipe(lambda d: d[d.index < SEAL]).dropna(axis=1, how="all").columns


def bars(key):
    r = u.loc[key]
    d = pd.read_parquet(R16 / r.exchange / "1h" / f"{r.symbol}.parquet",
                        columns=["open", "close", "quote_volume", "taker"])
    return d[(d.index < SEAL) & (d.index >= r.first_traded_bar) & (d.index <= r.last_traded_bar)]


btc = bars("binance:BTCUSDT")["close"]
br = np.log(btc).diff()
O = {}
for key in cols:
    d = bars(key)
    if len(d) < 24 * 20:
        continue
    r = np.log(d["close"]).diff().clip(-.5, .5)
    day = d.index.floor("D")
    hr = d.index.hour
    qv, tk = d["quote_volume"], d["taker"].fillna(.5)
    sf = (2 * tk - 1) * qv
    b1 = br.reindex(d.index).shift(1)
    dn = r < 0
    f = {"s_asia": r.where(hr < 8), "s_eu": r.where((hr >= 8) & (hr < 16)), "s_us": r.where(hr >= 16),
         "r1": r, "r2": r**2, "r3": r**3, "r2dn": (r**2).where(dn), "rb1": r * b1, "rb0": r * b1.shift(-1), "b2": b1**2,
         "sf": sf, "sf_dn": sf.where(dn), "qv_dn": qv.where(dn), "sf_up": sf.where(~dn), "qv_up": qv.where(~dn),
         "sf2": (sf / 1e6) ** 2, "rsf": r * sf / 1e6, "absr": r.abs(), "qv": qv, "qv_us": qv.where(hr >= 16), "qv_asia": qv.where(hr < 8),
         "sf_us": sf.where(hr >= 16), "sf_asia": sf.where(hr < 8), "nbuy": (tk > .5).astype(float)}
    for k, s in f.items():
        O.setdefault(k, {})[key] = s.groupby(day).sum()
BV = ROOT / "data/cache/binance_vision/premium_1h"
POS = ROOT / "data/cache/round11_positioning/binance_daily"
for key in cols:
    ex, sym = key.split(":")
    if ex != "binance":
        p = ROOT / f"data/cache/round11_positioning/bybit/{sym}.parquet"
        if p.exists():
            d = pd.read_parquet(p)
            d = d[d.index < SEAL]
            O.setdefault("by_oi", {})[key], O.setdefault("by_buy", {})[key] = d["oi"], d["buy"]
        continue
    p = BV / f"{sym}.parquet"
    if p.exists():
        d = pd.read_parquet(p, columns=["p_close"])["p_close"]
        d = d[d.index < SEAL]
        O.setdefault("prem", {})[key] = d.groupby(d.index.floor("D")).mean()
    p = POS / f"{sym}.parquet"
    if p.exists():
        d = pd.read_parquet(p)
        d.index = pd.to_datetime(d["day"], utc=True)
        d = d[d.index < SEAL]
        for c in ("oi_last", "oiv_last", "oiv_mean", "tta_mean", "ttp_mean", "ls_mean", "ls_last"):
            O.setdefault(c, {})[key] = d[c].where(d[c] > 0)
for k, m in O.items():
    pd.DataFrame(m).sort_index().astype(np.float32).to_parquet(out / f"{k}.parquet")
print("facts", len(O), "coins", len(O["r1"]))
