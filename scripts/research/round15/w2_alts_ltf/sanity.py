"""Bar sanity before any result: per year, over every universe coin's 15m bars inside its member months: flat bars,
zero opens, missing (filled) bars, member months without data; plus a 15m->1h reconciliation against perp_1h on 20
coins. Writes out/sanity.md."""
from __future__ import annotations

import numpy as np
import pandas as pd

import common as C


def main() -> None:
    C.OUT.mkdir(exist_ok=True)
    rows, nodata = [], []
    syms = C.universe()
    for sym in syms:
        d = C.load15(sym)
        if d is None:
            nodata.append(sym)
            continue
        mm = C.member_mask(sym, d.index)
        x = d[mm & (d.index >= C.START)]
        if x.empty:
            nodata.append(sym)
            continue
        flat = (x["open"] == x["high"]) & (x["high"] == x["low"]) & (x["low"] == x["close"]) & ~x["filled"]
        g = pd.DataFrame({"bars": 1, "filled": x["filled"].astype(int), "flat": flat.astype(int),
                          "zero_open": (x["open"] <= 0).astype(int), "taker_nan": (x["taker"].isna() & ~x["filled"]).astype(int)},
                         index=x.index)
        y = g.groupby(g.index.year).sum()
        y["sym"] = sym
        rows.append(y)
    t = pd.concat(rows).groupby(level=0).sum(numeric_only=True)
    t["filled_pct"] = (100 * t["filled"] / t["bars"]).round(3)
    t["flat_pct"] = (100 * t["flat"] / t["bars"]).round(3)
    # member months with no 15m bars
    mem = C.members()
    miss = 0
    tot = 0
    have = {}
    for sym in syms:
        d = C._raw15(sym)
        have[sym] = set(d.index.strftime("%Y-%m")) if d is not None else set()
    for m, v in mem.items():
        if "2020-10" <= m <= "2026-10":
            for s in v:
                tot += 1
                miss += m not in have.get(s, set())
    # 15m -> 1h reconciliation
    rec = []
    rng = np.random.default_rng(7)
    for sym in rng.choice(syms, 20, replace=False):
        d = C._raw15(sym)
        h = C.load1h(sym)
        if d is None or h is None:
            continue
        a = d.resample("1h").agg({"open": "first", "high": "max", "low": "min", "close": "last", "quote_volume": "sum"})
        j = a.join(h[["open", "high", "low", "close", "quote_volume"]], rsuffix="_h", how="inner").dropna()
        j = j[j["quote_volume"] > 0]
        rec.append({"sym": sym, "hours": len(j),
                    "close_mismatch": int((~np.isclose(j["close"], j["close_h"], rtol=1e-9)).sum()),
                    "high_mismatch": int((~np.isclose(j["high"], j["high_h"], rtol=1e-9)).sum()),
                    "qv_rel_err_max": float((j["quote_volume"] / j["quote_volume_h"] - 1).abs().max())})
    rec = pd.DataFrame(rec)
    txt = ["# Bar sanity (15m, universe coins inside member months)", "",
           f"Universe coins {len(syms)}; without any 15m data {len(nodata)}: {', '.join(nodata[:20])}", "",
           f"Member months 2020-10..2026-10: {tot}; months without 15m data: {miss}", "",
           C.md(t), "", "15m aggregated to 1h vs perp_1h (20 random coins):", "", C.md(rec, index=False)]
    (C.OUT / "sanity.md").write_text("\n".join(txt) + "\n")
    print(t[["bars", "filled_pct", "flat_pct", "zero_open", "taker_nan"]].to_string())
    print("no data:", len(nodata), "member months missing:", miss, "/", tot)
    print("rec mismatches close/high:", int(rec.close_mismatch.sum()), int(rec.high_mismatch.sum()), "of", int(rec.hours.sum()))


if __name__ == "__main__":
    main()
