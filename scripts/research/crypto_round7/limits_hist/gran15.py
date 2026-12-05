"""Candle size check (information only): the live broker walks a 1h-plan order on 1m, then 5m bars; this study walks 1h bars,
where the stop-first rule bites more and the protect exits act a bar later. For the intraday plans of the coins that have a
15m perp cache (60 coins, perp_15m), walk the same plans again on 15m perp bars and compare R per plan, hold and protect."""
import sys
from bisect import bisect_left
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # -I drops the script folder
import numpy as np
import pandas as pd
from common import OUT
from engine import Bars, run_limit
from gen import GUARD, PERP, costs_of
from analyze import ct, load

import crypto_pit_data as P

inv = {v: k for k, v in PERP.items() if v}
d = load("intraday", 24)
rows = []
for f in sorted((P.CACHE / "perp_15m").glob("*.parquet")):
    spot = inv.get(f.stem)
    if spot is None:
        continue
    x = d[(d["coin"] == spot) & d["perp"]]
    if x.empty:
        continue
    b = pd.read_parquet(f)
    b = b[b["volume"] > 0]
    B = Bars(b.index.as_unit("s").asi8.tolist(), b["open"].tolist(), b["high"].tolist(), b["low"].tolist(), b["close"].tolist(), 900)
    perp_c, _, _ = costs_of(spot)
    k = 1e6 if f.stem.startswith(("1000000", "1M")) else 1e3 if f.stem.startswith("1000") else 1.0  # 1000SHIBUSDT quotes 1000 SHIB
    for r in x.itertuples():
        sgn = 1 if r.side == "long" else -1
        j0 = bisect_left(B.ts, r.t_dec)
        if j0 >= len(B.ts) or B.ts[j0] > r.t_dec + 900:
            continue
        o = {}
        for st, g in (("hold", None), ("prot", GUARD)):
            q = run_limit(sgn, r.L * k, r.stop * k, r.target * k, j0, r.t_open + 11 * 3600, B, perp_c, g)
            o[st] = q["r"] if q["filled"] else 0.0
            o[st + "_f"] = q["filled"]
        rows.append({"coin": spot, "side": r.side, "day": int(r.t_dec // 86400), "h1_hold": getattr(r, "L_hold_r") if r.L_hold_filled else 0.0,
                     "h1_prot": getattr(r, "L_prot_r") if r.L_prot_filled else 0.0, "m15_hold": o["hold"], "m15_prot": o["prot"],
                     "h1_fill": bool(r.L_hold_filled), "m15_fill": bool(o["hold_f"])})
g = pd.DataFrame(rows)
print(len(g), "plans on", g.coin.nunique(), "coins with 15m perp bars")
out = {}
for side in ("long", "short"):
    z = g[g.side == side]
    rec = {"plans": len(z), "fill% 1h/15m": [round(100 * z.h1_fill.mean(), 1), round(100 * z.m15_fill.mean(), 1)]}
    for a in ("h1_hold", "m15_hold", "h1_prot", "m15_prot"):
        rec[a] = round(float(z[a].mean()), 4)
    for a, b2 in (("m15_hold", "h1_hold"), ("m15_prot", "h1_prot")):
        m, se, t = ct((z[a] - z[b2]).to_numpy(), z["day"].to_numpy())
        rec[f"{a}-{b2}"] = [round(m, 4), round(t, 2)]
    m, se, t = ct(((z["m15_prot"] - z["m15_hold"]) - (z["h1_prot"] - z["h1_hold"])).to_numpy(), z["day"].to_numpy())
    rec["(prot-hold) 15m minus 1h"] = [round(m, 4), round(t, 2)]
    out[side] = rec
    print(side, rec)
import json
(OUT / "gran15.json").write_text(json.dumps(out, indent=1))
