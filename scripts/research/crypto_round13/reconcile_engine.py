"""Reconcile lib.walk against the official engine (BRIEF_COMMON method 5): the same BTCUSDT perp 1h bars (built from
the 1m cache), the engine's own entries, its stop distance and time stop; funding off in both. 2024 only (validation
year, an engine sanity check, not a strategy result).  .venv/bin/python -I scripts/research/crypto_round13/reconcile_engine.py"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[2] / "src"))
import lib  # noqa: E402
from edgewise.backtest import engine  # noqa: E402
from edgewise.strategies.spec import load_spec  # noqa: E402

m1 = pd.read_parquet(lib.CACHE / "perp_1m" / "BTCUSDT.parquet")
m1 = m1[(m1.index >= "2024-01-01") & (m1.index < "2025-01-01")]
h1 = m1[["open", "high", "low", "close", "volume"]].resample("1h").agg(
    {"open": "first", "high": "max", "low": "min", "close": "last", "volume": "sum"}).dropna()
spec = load_spec(HERE / "specs" / "reconcile-btc-1h.yaml")
res = engine.run(spec, h1, "BINANCE:BTCUSDT.P", costs=engine.Costs(0.05, 0.05, 2.0, 0.0, 1e-12))  # tiny funding: the engine refuses 0 on a perp
et = res.trades
fake = object.__new__(lib.Bars)
fake.sym = "BTCUSDT"
fake.t = h1.index.tz_convert(None).to_numpy("datetime64[m]").astype("int64")
fake.o, fake.h, fake.l, fake.c = (h1[k].to_numpy(float) for k in ("open", "high", "low", "close"))
fake.f_t, fake.f_v = np.array([], dtype="int64"), np.array([], float)
rows = []
for x in et.itertuples():
    side = 1 if x.side == "long" else -1
    m_in = lib.to_min(x.entry_time)
    S = abs(x.entry - x.stop) / x.entry
    w = lib.walk(fake, m_in, m_in + 6 * 60, side, S)
    if w is None:     # the engine's last trade can end at the data end
        continue
    rows.append({"engine_R": x.r, "mine_R": w["R"], "engine_reason": x.reason, "mine_why": w["why"]})
d = pd.DataFrame(rows)
out = {"trades": int(len(et)), "compared": int(len(d)), "engine_meanR": float(d["engine_R"].mean()),
       "mine_meanR": float(d["mine_R"].mean()), "max_abs_gap": float((d["engine_R"] - d["mine_R"]).abs().max()),
       "share_gap_lt_0.01R": float(((d["engine_R"] - d["mine_R"]).abs() < 0.01).mean()),
       "reasons_engine": d["engine_reason"].value_counts().to_dict(), "reasons_mine": d["mine_why"].value_counts().to_dict()}
(lib.OUT / "reconcile_engine.json").write_text(json.dumps(out, indent=1))
print(out)
