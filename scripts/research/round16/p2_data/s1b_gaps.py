"""Task 1b: compare the archive inventory with the 1h / 15m sets on disk -> inventory.csv, binance_gaps.csv,
binance_exchangeinfo.json (one fapi exchangeInfo call, compact), plan.json (what s2 downloads).

  .venv/bin/python -I scripts/research/round16/p2_data/s1b_gaps.py
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as c  # noqa: E402

sys.path.insert(0, str(c.ROOT / "src"))
from edgewise.data.crypto_universe import not_a_coin  # noqa: E402  (the project's own helper, as the phase 2 brief says)

EXTRA_DIRS_1H = [c.ROOT / "data" / "cache" / "round13_crypto" / "perp_1h_ext"]
DISK = {
    "1h": [c.BV / "perp_1h"] + EXTRA_DIRS_1H,
    "15m": [c.BV / "perp_15m", c.ROOT / "scripts" / "research" / "round15" / "w2_alts_ltf" / "data" / "perp_15m"],
}


def exchange_info() -> dict:
    f = c.HERE / "binance_exchangeinfo.json"
    if f.exists():
        return json.loads(f.read_text())
    raw = c.get("https://fapi.binance.com/fapi/v1/exchangeInfo")
    info = json.loads(raw)
    out = {s["symbol"]: {"status": s.get("status"), "contractType": s.get("contractType"), "quote": s.get("quoteAsset"),
                         "underlying": s.get("underlyingType"), "sub": s.get("underlyingSubType"),
                         "onboard": s.get("onboardDate")} for s in info["symbols"]}
    f.write_text(json.dumps(out))
    return out


def kind(sym: str) -> str:
    if "_" in sym:
        return "dated_future"
    if sym.endswith("USDT"):
        return "usdt_perp"
    if sym.endswith("USDC"):
        return "usdc_perp"
    return "other"


def norm_base(sym: str) -> str:
    """BTCUSDT -> BTC, 1000PEPEUSDT -> PEPE, 1MBABYDOGEUSDT -> BABYDOGE, 10000000AIDOGEUSDT -> AIDOGE.
    (crypto_universe._base strips 1000000 before 10000000 and leaves 0AIDOGE, so this has its own regex.)"""
    return re.sub(r"^1(0{3,8}|M)(?=[A-Z0-9])", "", sym[:-4])


def disk_months(sym: str, iv: str) -> set[str]:
    have: set[str] = set()
    for d in DISK[iv]:
        f = d / f"{sym}.parquet"
        if f.exists():
            idx = pd.read_parquet(f, columns=["close"]).index
            have |= set(idx.strftime("%Y-%m"))
    return have


def main() -> None:
    inv = json.loads((c.HERE / "inventory.json").read_text())
    info = exchange_info()
    bases = {norm_base(s) for s in inv if kind(s) == "usdt_perp"}
    coin_syms = set(json.loads((c.BV / "perp_coin_symbols.json").read_text()))
    rows, plan, gaps = [], {}, []
    for sym, d in sorted(inv.items()):
        k = kind(sym)
        a = {iv: [m for m, _ in d[iv] if m <= c.LAST_MONTH] for iv in ("1h", "15m")}
        ei = info.get(sym, {})
        base = sym[:-4]
        hcoin = k == "usdt_perp" and not not_a_coin(norm_base(sym), bases)
        tradfi = bool(ei) and ei.get("underlying") not in (None, "COIN")
        # a TradFi perp whose archive starts before TradFi perps existed (2025-08) reused a dead coin's symbol
        reused = tradfi and ei.get("underlying") in ("EQUITY", "HK_EQUITY", "KR_EQUITY", "CN_EQUITY") and a["1h"] and min(a["1h"]) < "2025-08"
        row = {"symbol": sym, "kind": k, "arch_1h_months": len(a["1h"]), "arch_15m_months": len(a["15m"]),
               "arch_first": min(a["1h"], default=""), "arch_last": max(a["1h"], default=""),
               "in_exchangeinfo": bool(ei), "underlying": ei.get("underlying", ""), "norm_base": norm_base(sym),
               "not_a_coin": not hcoin, "reused_symbol": False, "odd_id": not re.fullmatch(r"[A-Z0-9]{1,20}", sym[:-4]),
               "on_disk_coin_list": sym in coin_syms}
        if k != "usdt_perp" or not a["1h"]:
            reason = {"dated_future": "dated delivery contract, not a perpetual", "usdc_perp": "USDC-margined perp (quote not USDT)",
                      "other": "not a USDT or USDC contract"}.get(k, "no 1h monthly files in the archive")
            row.update({"class": "skip", "reason": reason})
            gaps.append({"symbol": sym, "gap": "not fetched", "reason": reason, "arch_1h_months": len(a["1h"]),
                         "arch_15m_months": len(a["15m"])})
            rows.append(row)
            continue
        if not hcoin:
            row.update({"class": "not_coin", "reason": "crypto_universe.not_a_coin: stablecoin, fiat, gold, wrapped, leveraged or ratio"})
        elif reused:
            row.update({"class": "coin", "reason": "", "reused_symbol": True})
        elif tradfi:
            row.update({"class": "not_coin", "reason": f"exchangeInfo underlyingType={ei.get('underlying')} ({ei.get('sub')})"})
        else:
            row.update({"class": "coin", "reason": ""})
        # what to download: archive months with no bar on disk
        for iv in ("1h", "15m"):
            have = disk_months(sym, iv)
            need = [m for m in a[iv] if m not in have]
            row[f"disk_{iv}_months"] = len(have)
            row[f"need_{iv}"] = len(need)
            if row["class"] == "coin" and need:
                plan.setdefault(sym, {})[iv] = need
            if need:
                why = ("no file on disk" if not have else
                       ("months after the cache end (2026-11)" if min(need) > max(have) else "months missing inside or before the cached span"))
                if row["class"] == "not_coin":
                    why = f"{why}; symbol excluded by not_a_coin ({row['reason']})"
                if row["class"] == "not_coin":
                    why += "; bars not fetched for non-coins"
                gaps.append({"symbol": sym, "gap": f"{iv} {len(need)} of {len(a[iv])} archive months missing", "reason": why,
                             "arch_1h_months": len(a["1h"]), "arch_15m_months": len(a["15m"])})
        rows.append(row)
    df = pd.DataFrame(rows)
    df.to_csv(c.HERE / "inventory.csv", index=False)
    pd.DataFrame(gaps).to_csv(c.HERE / "binance_gaps.csv", index=False)
    (c.HERE / "plan.json").write_text(json.dumps(plan))
    print(df["kind"].value_counts().to_dict())
    print(df.loc[df["kind"] == "usdt_perp", "class"].value_counts().to_dict())
    print("plan symbols", len(plan), "1h months", sum(len(v.get("1h", [])) for v in plan.values()),
          "15m months", sum(len(v.get("15m", [])) for v in plan.values()))
    print("gap rows", len(gaps))


if __name__ == "__main__":
    main()
