"""Fill the tick size (mintick) of each symbol in a TradingView drawings export that has none.

Usage: .venv/bin/python scripts/fill_tradingview_ticks.py config/tradingview/drawings-YYYY-MM-DD.json

A storage export (pull_tradingview_drawings.mjs --all) reads drawings without opening each symbol, so TradingView's
tick size is unknown; position drawings need it for their stop and target (ticks x tick size). Sources, in order:
- crypto venues: the venue's own tick size through ccxt (public market list, no keys);
- IDX: TradingView uses the exchange's price bands at today's price (1 / 2 / 5 / 10 / 25 rupiah), today's close from
  Yahoo in one batch request;
- US stocks 0.01; forex pairs 0.00001, JPY pairs 0.001;
- last, for a symbol no source knows (delisted perpetuals): a position drawing that stores its target as a 4th point
  gives tick = (target - entry) / profit ticks, used only when that lands on a clean tick (1, 2, 2.5, 5 x 10^n);
- anything else (indices, commodities, crypto market caps) stays empty and is listed.
Each filled symbol gets `tickSource`. Existing ticks (read from TradingView itself) are never changed.
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import ccxt

from edgewise.data import instruments
from edgewise.data.market import CEX, DataError, ccxt_client, ccxt_symbol

VENUES = {**CEX, "BITGET": "bitget", "BITSTAMP": "bitstamp", "MEXC": "mexc", "BINANCEUS": "binanceus"}
US = {"NASDAQ", "NYSE", "AMEX", "ARCA", "BATS"}
FX = {"FX", "OANDA", "FX_IDC", "FOREXCOM", "PEPPERSTONE", "TRADENATION"}


def idx_tick(price: float) -> int:
    """IDX price bands (IDX trading rules): below 200 a 1-rupiah tick, then 2, 5, 10 and 25 from 5,000 up."""
    return 1 if price < 200 else 2 if price < 500 else 5 if price < 2000 else 10 if price < 5000 else 25


def venue_tick(ex, ticker: str) -> float | None:
    m = ex.markets.get(ccxt_symbol(ex, ticker))
    p = (m or {}).get("precision", {}).get("price")
    if p is None:
        return None
    return float(p) if ex.precisionMode == ccxt.TICK_SIZE else 10 ** -int(p)


def idx_closes(symbols: list[str]) -> dict[str, float]:
    import yfinance as yf

    ys = {instruments.yahoo_symbol(s): s for s in symbols}
    df = yf.download(list(ys), period="7d", interval="1d", progress=False, auto_adjust=False, group_by="ticker")
    out = {}
    for y, s in ys.items():
        try:
            c = df[y]["Close"].dropna()
        except KeyError:
            continue
        if len(c):
            out[s] = float(c.iloc[-1])
    return out


def drawn_tick(shapes: list[dict]) -> float | None:
    """TradingView's own tick, read off a position drawing whose 4th point is its target (not every one stores it)."""
    seen: dict[float, int] = {}
    for d in shapes:
        lvl = (d.get("props") or {}).get("profitLevel")
        if not d["tool"].startswith("LineToolRiskReward") or len(d["points"]) < 4 or not lvl:
            continue
        x = abs(d["points"][3]["price"] - d["points"][0]["price"]) / lvl
        if x <= 0:
            continue
        e = math.floor(math.log10(x))
        for c in (1, 2, 2.5, 5, 10):
            if abs(x / 10**e - c) / c < 0.02:
                t = round(c * 10**e, 12)
                seen[t] = seen.get(t, 0) + 1
    return max(seen, key=seen.get) if seen else None


def main(path: str) -> None:
    p = Path(path)
    data = json.loads(p.read_text())
    syms = data["symbols"]
    todo = [s for s, v in syms.items() if not v.get("mintick")]
    filled, missing = {}, []
    for venue, name in VENUES.items():
        mine = [s for s in todo if s.split(":")[0] == venue]
        if not mine:
            continue
        try:
            ex = ccxt_client(name)
        except (DataError, ccxt.BaseError) as e:  # a venue that cannot be reached: its symbols stay empty
            print(f"{venue}: {e}"[:160])
            continue
        for s in mine:
            try:
                t = venue_tick(ex, s.split(":", 1)[1])
            except DataError:  # a ticker that cannot be split into base and quote
                t = None
            if t:
                filled[s] = (t, f"{name} market list (ccxt)")
    idx = [s for s in todo if s.startswith("IDX:")]
    if idx:
        for s, c in idx_closes(idx).items():
            filled[s] = (idx_tick(c), f"IDX price band at {c:,.0f} (Yahoo close)")
    for s in todo:
        pre, _, tk = s.partition(":")
        if s in filled:
            continue
        if pre in US:
            filled[s] = (0.01, "US stock cent")
        elif pre in FX and len(tk) == 6:
            filled[s] = (0.001 if tk.endswith("JPY") else 0.00001, "forex pip fraction")
        elif t := drawn_tick(syms[s]["shapes"]):
            filled[s] = (t, "read off a position drawing's target point")
        else:
            missing.append(s)
    for s, (t, src) in filled.items():
        syms[s]["mintick"], syms[s]["tickSource"] = t, src
    p.write_text(json.dumps(data))
    pos = lambda s: sum(1 for x in syms[s]["shapes"] if x["tool"].startswith("LineToolRiskReward"))
    print(f"filled {len(filled)} of {len(todo)} symbols without a tick; still empty {len(missing)} "
          f"({sum(pos(s) for s in missing)} position drawings): {', '.join(missing[:20])}")


if __name__ == "__main__":
    main(sys.argv[1])
