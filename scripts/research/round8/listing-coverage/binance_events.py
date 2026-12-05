"""Binance USDT-M perp listings before 2024-07-01, classified spot-first / perp-first, from the cached archive
(data/cache/binance_vision: perp_1h, spot_1d, funding) plus fapi exchangeInfo onboardDate (one request, cached).

Listing day of a perp = UTC day of its first traded 1h candle (archive; delisted perps included).
Spot-first = the coin's Binance spot listing that is live at the perp's start began at least 3 days before the perp.
Perp-first = everything else, split into: sim (spot began within 3 days either side), spot_later (spot began more than
3 days after the perp), no_spot (no spot bar before the cut), old_spot_dead (the ticker had a spot pair that had stopped
trading before the perp: ticker reuse or relaunch). Coin match: spot <BASE>USDT under the raw or normalised base
(1000PEPE -> PEPE) and the 1000/1000000/1M prefixed forms.

  .venv/bin/python -I scripts/research/round8/listing-coverage/binance_events.py
"""
import sys
from itertools import pairwise
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as C  # noqa: E402
import net  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

D3 = pd.Timedelta("3D")


def segments(idx: pd.DatetimeIndex) -> list[tuple[pd.Timestamp, pd.Timestamp]]:
    cut = [0, *np.flatnonzero(pd.Series(idx).diff().gt(pd.Timedelta("2D")).to_numpy()), len(idx)]
    return [(idx[a], idx[b - 1]) for a, b in pairwise(cut)]


def build(cut: pd.Timestamp, perps: list[str], info: dict, daily_fn, fund_fn):
    """(events table, daily perp bars, funding by perp) for perps with a traded candle before `cut`.
    daily_fn(perp) -> daily bars < cut or None; fund_fn(perp) -> funding series < cut or None."""
    onboard = {s["symbol"]: pd.Timestamp(s["onboardDate"], unit="ms", tz="UTC") for s in info["symbols"]}
    nonc = {s["symbol"] for s in info["symbols"] if s.get("underlyingType", "COIN") != "COIN"}
    spot = set(C.spot_symbols())
    rows, bars, fund = [], [], {}
    for p in perps:
        if p in nonc or p in C.NONCOIN_BINANCE:
            continue
        d = daily_fn(p)
        if d is None:
            continue                      # first traded candle on or after the cut: never looked at
        pf = d.index[0]
        b = p[:-4]
        nb = C.ALIAS.get(b, C.norm(b))
        cands = sorted({x + "USDT" for x in (b, nb, "1000" + nb, "1000000" + nb, "1M" + nb)} & spot)
        sidx = pd.DatetimeIndex([])
        for s in cands:
            sd = C.spot_daily(s, cut)
            if sd is not None:
                sidx = sidx.union(sd.index)
        segs = segments(sidx) if len(sidx) else []
        active = [a for a, e in segs if a <= pf + D3 and e >= pf - D3]
        later = [a for a, e in segs if a > pf + D3]
        dead = [a for a, e in segs if e < pf - D3]
        if active and active[0] <= pf - D3:
            cls, sub, sfirst = "spot_first", "spot_first", active[0]
        elif active:
            cls, sub, sfirst = "perp_first", "sim", active[0]
        elif later:
            cls, sub, sfirst = "perp_first", "spot_later", later[0]
        elif dead:
            cls, sub, sfirst = "perp_first", "old_spot_dead", dead[0]
        else:
            cls, sub, sfirst = "perp_first", "no_spot", pd.NaT
        f = fund_fn(p)
        if f is not None:
            fund[p] = f
        f90 = None if f is None else f[(f.index >= pf) & (f.index < pf + pd.Timedelta("90D"))]
        rows.append({"perp": p, "base": b, "coin": nb, "perp_first": pf, "onboard": onboard.get(p, pd.NaT),
                     "cls": cls, "sub": sub, "spot_start": sfirst, "spot_syms": ",".join(cands),
                     "first_spot_ever": sidx[0] if len(sidx) else pd.NaT, "bars": len(d), "last": d.index[-1],
                     "fund_n": 0 if f is None else len(f), "fund_n90": 0 if f90 is None else len(f90),
                     "fund_first": pd.NaT if f is None else f.index[0]})
        bars.append(d.assign(perp=p))
    E = pd.DataFrame(rows)
    assert E.perp_first.max() < cut
    E["year"] = E.perp_first.dt.year
    B = pd.concat(bars)
    assert B.index.max() < cut
    return E, B, fund, nonc


def main():
    info = net.get_json("https://fapi.binance.com/fapi/v1/exchangeInfo")
    E, B, _, nonc = build(C.CUT, C.perp_symbols(), info, C.perp_daily, C.binance_funding)
    E.to_parquet(C.OUT / "binance_events.parquet")
    B.to_parquet(C.OUT / "binance_perp_1d.parquet")
    print("pre-cut Binance coin perps", len(E), "| non-coin skipped by exchangeInfo:", len(nonc & set(C.perp_symbols())))
    print(pd.crosstab(E.year, E["sub"]).to_string())
    ob = E.dropna(subset=["onboard"])
    dd = (ob.perp_first - ob.onboard.dt.floor("D")).dt.days
    print("onboardDate known for", len(ob), "| first bar day minus onboard day: ", dd.value_counts().sort_index().to_dict())
    print("funding: perps with a series", int((E.fund_n > 0).sum()), "| series starting after the first bar + 1 day",
          int(((E.fund_first - E.perp_first) > pd.Timedelta("1D")).sum()))


if __name__ == "__main__":
    main()
