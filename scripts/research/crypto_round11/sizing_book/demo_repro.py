"""Reconcile the notes' "demo +27.9% / -5.6%" for Listing Decay Short: the app's own `batch.demo_account` on the
holdout engine trades (cached by build_lds.py holdout), with config/risk.yaml as it is and with its portfolio limits
lifted (max open risk and the crypto bucket), so the effect of the skipped trades shows.

  .venv/bin/python -I scripts/research/crypto_round11/sizing_book/demo_repro.py     # writes OUT/demo_repro.json
"""

from __future__ import annotations

import copy
import hashlib
import json
import sys
from pathlib import Path

import pandas as pd
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib  # noqa: E402

from edgewise.backtest import batch  # noqa: E402

CUT = pd.Timestamp("2026-11-28", tz="UTC")


def main() -> None:
    key = hashlib.sha1((lib.FROZEN.read_text() + "swing" + "2017-08-01" + f"{CUT:%Y-%m-%d}" + CUT.isoformat() + "trim-age").encode()).hexdigest()[:12]
    d = lib.OUT / "engine" / "trades" / f"{lib.FROZEN.stem}-{key}"
    parts = [pd.read_parquet(p) for p in sorted(d.glob("*.parquet"))]
    t = pd.concat([p for p in parts if not p.empty and "entry_time" in p], ignore_index=True)
    t = t[~t["x2"] & (t["entry_time"] >= lib.DESIGN_CUT) & (t["entry_time"] < CUT)]
    recs = []
    for sym, g in t.groupby("symbol"):
        rr = batch.trade_records(g, sym, None)
        live = g[(g["entry"] * g["qty"]).abs() > 0]
        for rec, (_, x) in zip(rr, live.iterrows(), strict=True):   # full prices, as crypto_round2.evaluate does
            rec["entry"], rec["exit"], rec["stop"] = float(x["entry"]), float(x["exit"]), float(x["stop"])
        recs += rr
    risk = yaml.safe_load((lib.ROOT / "config" / "risk.yaml").read_text())
    eq0 = batch.MARKETS["crypto"]["equity"]
    out = {"trades": len(recs), "equity0": eq0}
    free = copy.deepcopy(risk)
    free["account"]["max_open_risk_pct"] = 100.0
    free["buckets"] = {k: 100.0 for k in free["buckets"]}
    for name, rk in (("risk_yaml_as_is", risk), ("without_max_open_risk_and_bucket", free)):
        dm = batch.demo_account(recs, eq0, 0, "crypto", rk)
        out[name] = {k: dm[k] for k in ("return_pct", "max_drawdown_pct", "taken", "skipped")}
    (lib.OUT / "demo_repro.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out))


if __name__ == "__main__":
    main()
