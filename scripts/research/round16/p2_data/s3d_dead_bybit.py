"""Task 3d: how many dead Bybit USDT perps are missing from the panel. Bybit's instruments-info still lists many
status=Closed perps (and serves their bars); this counts the perps named in Bybit delisting notices cached by round 12
(data/cache/round12_delist: announcement lists bybit_p*.json and bodies body_bybit_*.txt) that instruments-info does NOT list.
Writes bybit/dead_missing.csv.

  .venv/bin/python -I scripts/research/round16/p2_data/s3d_dead_bybit.py
"""
from __future__ import annotations

import glob
import json
import re
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as c  # noqa: E402

D = c.ROOT / "data" / "cache" / "round12_delist"
SYM = re.compile(r"\b([A-Z0-9]{1,20}USDT)\b")


def main() -> None:
    found: dict[str, dict] = {}
    for f in sorted(glob.glob(str(D / "bybit_p*.json"))):
        for x in json.load(open(f))["result"]["list"]:
            t = x["title"] + " " + x["description"]
            if "Perpetual" not in x["title"] or "Inverse" in x["title"] or "USDC" in x["title"]:
                continue
            ts = x.get("publishTime") or x.get("dateTimestamp")
            for s in SYM.findall(t):
                found.setdefault(s, {"src": "list", "notice_ms": ts})
    for f in sorted(glob.glob(str(D / "body_bybit_*.txt"))):
        t = open(f, encoding="utf-8", errors="ignore").read()
        head = t[:700]
        if not re.search(r"delist", head, re.I) or "Perpetual" not in head or re.search(r"Spot trading pair|Inverse|USDC Perpetual", head):
            continue
        for s in SYM.findall(head):
            found.setdefault(s, {"src": "body", "notice_ms": None})
    ins = pd.read_csv(c.HERE / "bybit" / "instruments.csv")
    status = dict(zip(ins.symbol, ins.status))
    perps = pd.read_csv(c.HERE / "bybit" / "perps_classified.csv")
    p = perps.set_index("symbol")
    rows = []
    for s, d in sorted(found.items()):
        st = status.get(s)
        row = {"symbol": s, "notice_source": d["src"], "instruments_status": st or "not listed",
               "served": st == "Closed"}
        if s in p.index:
            row.update({"on_binance": bool(p.loc[s, "on_binance"]), "not_a_coin": bool(p.loc[s, "not_a_coin"])})
        rows.append(row)
    df = pd.DataFrame(rows)
    df.to_csv(c.HERE / "bybit" / "dead_missing.csv", index=False)
    miss = df[df.instruments_status == "not listed"].copy()
    from s3b_bybit_fetch import bybit_base
    binv = pd.read_csv(c.HERE / "inventory.csv")
    bb = {bybit_base(s) for s in binv.loc[(binv["kind"] == "usdt_perp") & (binv["class"] == "coin"), "symbol"]}
    df["base"] = df.symbol.map(bybit_base)
    df["base_on_binance"] = df.base.isin(bb)
    df.to_csv(c.HERE / "bybit" / "dead_missing.csv", index=False)
    miss = df[df.instruments_status == "not listed"]
    print("perps named in Bybit delisting notices", len(df), df.instruments_status.value_counts().to_dict())
    print("missing from instruments-info", len(miss), "of which base also on Binance", int(miss.base_on_binance.sum()),
          "Bybit-only (bars lost)", int((~miss.base_on_binance).sum()))
    cl = ins[(ins.status == "Closed") & (ins.contractType == "LinearPerpetual") & (ins.quoteCoin == "USDT")]
    print("Closed USDT perps served by instruments-info", len(cl))

if __name__ == "__main__":
    main()
