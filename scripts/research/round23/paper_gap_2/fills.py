"""Prices paid: is every coin's price in the ledger inside the 1-minute bar of its moment, and what did the wait since 00:00 (04:00) cost?  fills.py <snapshot> ..."""
import env, json, sys
import numpy as np, pandas as pd
D = env.HERE / "data"
B = {p.stem: pd.read_parquet(p).set_index("t") for p in (D / "minutes").glob("*.parquet")}
OPEN = {"big_money_lean": 4, "lean_okx": 4, "big_money_lean_ban": 4, "lean_all": 4, "gate_crowd": 0, "coin_pick_book": 4}
print(len(B), "coins with minute bars", pd.to_datetime(max(b.index[-1] for b in B.values()), unit="ms"))
for s in sys.argv[1:]:
    for n in ("flow_book", "trend_book", "flow_v2", "flow_v2_ban", "flow_machine", "ml_book", "ml_picker", "ml_picker_ban", "miner_all", "big_money_lean", "big_money_lean_ban", "lean_okx", "lean_all", "gate_crowd", "coin_pick_book", "unlock_short", "coin_rotation_trend"):
        L = json.load(open(D / s / f"forward-bot/{n}.json")); t = L["last"]; t0 = t // 86400 * 86400 + 3600 * OPEN.get(n, 0)
        if t * 1000 < min(b.index[0] for b in B.values()) + 60000: continue
        out, off, drift, eq, miss = 0, [], 0.0, L["equity"], 0
        for c, p in L["positions"].items():
            b = B.get(c.replace("BINANCE:", "").removesuffix(".P")); m = int(t // 60 * 60000)
            if b is None or m not in b.index: miss += 1; continue
            lo, hi = b.low[[x for x in (m - 60000, m) if x in b.index]].min(), b.high[[x for x in (m, m + 60000) if x in b.index]].max()
            out += not lo * .9999 <= p["price"] <= hi * 1.0001; off.append(p["price"] / b.open[m] - 1)
            if int(t0 * 1000) in b.index: drift += p["qty"] * (p["price"] / b.open[int(t0 * 1000)] - 1) * b.open[int(t0 * 1000)]
        print(f"{s[5:]} {n:20s} {pd.Timestamp(t, unit='s'):%d %H:%M:%S} names {len(L['positions'])} without a bar {miss} outside the bar {out} median gap {1e4*np.median(np.abs(off)) if off else 0:.1f} bps | already moved since the planned hour, in the book's favour: ${drift:.0f}")
