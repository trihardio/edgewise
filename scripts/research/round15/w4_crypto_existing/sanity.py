"""Bar sanity of the sets W4 uses: perp 1h (ICT) and spot 1d (daily rules), PIT top-100 coins by year."""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np, pandas as pd
import core, h
from h import lib

res = {}
for fam, tf in (("ICT", "1h"), ("CR", "1d")):
    rows = []
    for sym in sorted(core.members(fam)):
        raw = lib.perp_1h(sym) if tf == "1h" else lib.spot(sym, "1d")
        if raw is None:
            rows.append({"sym": sym, "missing": 1}); continue
        raw = raw[raw.index <= core.LAST_BAR]
        if len(raw) == 0:
            continue
        flat = (raw["open"] == raw["high"]) & (raw["high"] == raw["low"]) & (raw["low"] == raw["close"])
        zero_open = raw["open"] <= 0
        zero_vol = raw["volume"] <= 0
        step = pd.Timedelta(tf.replace("d", "D"))
        gaps = raw.index.to_series().diff().dropna()
        gap_n = (gaps > step * 1.01).groupby(gaps.index.year).sum()
        gap_big = (gaps > pd.Timedelta("2D")).groupby(gaps.index.year).sum()
        bad_hl = ((raw["high"] < raw[["open", "close"]].max(axis=1) - 1e-12) | (raw["low"] > raw[["open", "close"]].min(axis=1) + 1e-12)).sum()
        rows.append({"sym": sym, "n": len(raw), "flat": int(flat.sum()), "zero_open": int(zero_open.sum()), "zero_vol": int(zero_vol.sum()), "bad_hl": int(bad_hl),
                     **{f"gap{int(y)}": int(v) for y, v in gap_n.items()}, **{f"gap2d_{int(y)}": int(v) for y, v in gap_big.items()}})
    d = pd.DataFrame(rows).fillna(0)
    tot = {k: int(d[k].sum()) for k in d.columns if k not in ("sym",)}
    res[fam] = {"coins": int(len(d)), "totals": tot, "coins_with_flat": int((d.get("flat", 0) > 0).sum()), "coins_missing": int(d.get("missing", pd.Series([0])).sum())}
(h.OUT / "sanity.json").write_text(json.dumps(res, indent=1))
for k, v in res.items():
    t = v["totals"]
    print(k, "coins", v["coins"], "missing files", v["coins_missing"], "bars", t.get("n"), "flat", t.get("flat"), "zero_open", t.get("zero_open"), "zero_vol", t.get("zero_vol"), "bad_hl", t.get("bad_hl"))
    print("  gaps by year (> 1 bar step):", {k2[3:]: v2 for k2, v2 in t.items() if k2.startswith("gap20")}, "| > 2 days:", {k2[7:]: v2 for k2, v2 in t.items() if k2.startswith("gap2d_")})
