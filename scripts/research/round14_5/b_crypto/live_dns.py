"""Task 1: Delisting Notice Short in the live stretch after round 10's event window (2026-11-01..2026-12-12).

Notices: Binance Delisting catalog 161 (public CMS list, out/cat161_live.json). After 2026-11-01 one coin-delisting
notice exists: 2026-12-08 03:00 "Binance Will Delist GLMR, GNS, HEI, MOVR on 2026-12-22" (spot delisting; the other
titles are margin, Alpha, pair-only removals or postponements, all excluded by the round 10 rules). The live strategy
takes delistings only (tags left out). Simulated with round 10's own short_trade (72 h, 2 x ATR24 stop, fee 0.05%,
slippage 30 bps, real funding; k = 2 for 2x) on Binance USDT-M perp 1h bars fetched here (no key).
Writes out/dns_live.csv.
"""
from __future__ import annotations

import json
import sys

import pandas as pd

import bc
import fetch_ext as F

sys.path.insert(0, str(bc.ROOT / "scripts" / "research" / "crypto_round10" / "event_shorts"))
import lib as EL  # noqa: E402

NOTICE = pd.Timestamp(json.loads((bc.OUT / "cat161_live.json").read_text())[1]["releaseDate"], unit="ms", tz="UTC")
COINS = ["GLMR", "GNS", "HEI", "MOVR"]
EL.BAR_END_ALL = pd.Timestamp("2026-12-12 19:00", tz="UTC")


def bars(p: str) -> pd.DataFrame | None:
    a = pd.read_parquet(EL.perp_file(p)) if EL.perp_file(p).exists() else None
    b = F.klines(f"{F.FAPI}/fapi/v1/klines", p, "1h", pd.Timestamp("2026-10-31", tz="UTC"), F.NOW, 1500)
    d = bc._merge(a, b)
    if d is None or d.empty:
        return None
    return d[d["quote_volume"] > 0]


def main() -> None:
    title = json.loads((bc.OUT / "cat161_live.json").read_text())[1]["title"]
    assert "GLMR, GNS, HEI, MOVR" in title, title
    perps = json.loads((bc.OUT / "fapi_perps.json").read_text())
    rows = []
    for c in COINS:
        p = f"{c}USDT"
        st = perps.get(p, [None])[0]
        b = bars(p) if p in perps else None
        row = {"coin": p, "notice": NOTICE, "perp_status_now": st, "traded_bars_24h_before": 0}
        if b is not None:
            pre = b[(b.index >= NOTICE - pd.Timedelta("24h")) & (b.index < NOTICE)]
            row["traded_bars_24h_before"] = len(pre)
            e = EL.entry_hour(NOTICE)
            if len(pre) and e in b.index:
                if not (bc.EXT / "funding" / f"{p}.parquet").exists():
                    x = F.get(f"{F.FAPI}/fapi/v1/fundingRate?symbol={p}&startTime={int(pd.Timestamp('2026-11-20', tz='UTC').timestamp() * 1000)}&limit=1000") or []
                    fd = pd.DataFrame({"rate": [float(r["fundingRate"]) for r in x]},
                                      index=pd.to_datetime([int(r["fundingTime"]) for r in x], unit="ms", utc=True))
                    F.save("funding", p, fd[fd.index < F.NOW])
                f = bc.funding(p)
                fr = f["rate"] if f is not None else None
                cn = EL.Coin(p, b, fr)
                for k in (1.0, 2.0):
                    r = EL.short_trade(cn, NOTICE, e, 72, True, k, atr_ref=NOTICE)
                    if r:
                        row |= {f"R_{int(k)}x": r["R"], f"reason_{int(k)}x": r["reason"], "entry": r["entry"], "exit": r["exit"],
                                "risk_pct": r["risk"] * 100}
        rows.append(row)
    d = pd.DataFrame(rows)
    d.to_csv(bc.OUT / "dns_live.csv", index=False)
    print(d.to_string())


if __name__ == "__main__":
    main()
