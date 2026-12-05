"""The listing-coverage pipeline for any end date: data (cached archive + polite REST top-ups), groups, the frozen rule and
both controls through study.evaluate. holdout_look.py calls it ONCE with end = 2026-11-28, decisions from 2024-07-01.
window_check.py calls it with end = 2024-07-01 (design data only) to prove the code path reproduces the design table.

`end` becomes the guard for this process (common.CUT = end): every bar and funding row dated on or after `end` is
dropped before anything is computed, and asserted.

Data for an end after the archive (top_up=True):
  Binance perps: the cached 1h archive (data.binance.vision, delisted included, runs to 2026-11-01) plus, for perps
    TRADING in fapi exchangeInfo, daily klines from fapi/v1/klines for the days the archive lacks (from onboardDate - 2
    days when the archive has no file); funding from the cache plus fapi/v1/fundingRate for perps first traded on or
    after 2024-05-01 when the cached series stops before `end` (other perps, used only as same-day control coins, fall
    back to the flat 0.03%/day charge where the cache stops);
  Binance spot: the cached daily archive (to 2026-11-27);
  Bybit: instruments (Trading + Closed), daily klines and funding history per perp launched from 30 days before the
    first decision day, exactly as bybit_fetch.py did for the design.
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import common as C  # noqa: E402
import net  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

DAY_MS = 86_400_000
FUND_FROM = pd.Timestamp("2024-05-01", tz="UTC")


def _rest_daily(p: str, start: pd.Timestamp, end: pd.Timestamp) -> pd.DataFrame | None:
    s, e = int(start.timestamp() * 1000), int(end.timestamp() * 1000) - 1
    rows = []
    while s < e:
        j = net.get_json(f"https://fapi.binance.com/fapi/v1/klines?symbol={p}&interval=1d&startTime={s}&endTime={e}&limit=1000")
        if not j:
            break
        rows += j
        if len(j) < 1000:
            break
        s = int(j[-1][0]) + DAY_MS
    if not rows:
        return None
    d = pd.DataFrame([r[:8] for r in rows], columns=["t", "open", "high", "low", "close", "volume", "ct", "quote_volume"])
    d.index = pd.to_datetime(d.pop("t").astype("int64"), unit="ms", utc=True)
    d = d.drop(columns="ct").astype(float)
    d = d[(d.index < end) & (d.quote_volume > 0)]
    d["hours"] = np.nan
    d.index.name = "time"
    return None if d.empty else d


def _rest_funding(p: str, start: pd.Timestamp, end: pd.Timestamp) -> pd.Series | None:
    s, e = int(start.timestamp() * 1000), int(end.timestamp() * 1000) - 1
    rows = []
    while s < e:
        j = net.get_json(f"https://fapi.binance.com/fapi/v1/fundingRate?symbol={p}&startTime={s}&endTime={e}&limit=1000")
        if not j:
            break
        rows += [(int(x["fundingTime"]), float(x["fundingRate"])) for x in j]
        if len(j) < 1000:
            break
        s = int(j[-1]["fundingTime"]) + 1
    if not rows:
        return None
    r = pd.Series(dict(rows)).sort_index()
    r.index = pd.to_datetime(r.index, unit="ms", utc=True)
    r = r[r.index < end]
    return None if r.empty else r


def run(end: pd.Timestamp, d0: pd.Timestamp | None, out: Path, top_up: bool) -> dict:
    import binance_events as BE  # noqa: E402
    import bybit_fetch as BF  # noqa: E402

    C.CUT = end                        # the guard of this process
    import study as S                  # noqa: E402  (reads C.CUT at call time)
    import crypto_pit_data as pit      # noqa: E402  (on sys.path through study -> round-7 lib)

    out.mkdir(parents=True, exist_ok=True)
    net.GAP["fapi.binance.com"] = 0.7  # fundingRate shares 500 requests / 5 min / IP
    info = net.get_json("https://fapi.binance.com/fapi/v1/exchangeInfo")
    live = {s["symbol"]: s for s in info["symbols"] if s.get("contractType") == "PERPETUAL" and s.get("quoteAsset") == "USDT"
            and s.get("underlyingType", "COIN") == "COIN" and s.get("status") == "TRADING" and pit.is_coin(s["symbol"])}
    perps = sorted(set(C.perp_symbols()) | (set(live) if top_up else set()))

    def daily(p: str):
        d = C.perp_daily(p, end)
        if not top_up or p not in live:
            return d
        if d is not None and d.index[-1] >= end - pd.Timedelta("2D"):
            return d
        start = d.index[-1] + pd.Timedelta("1D") if d is not None else (
            pd.Timestamp(live[p]["onboardDate"], unit="ms", tz="UTC").floor("D") - pd.Timedelta("2D"))
        x = _rest_daily(p, start, end)
        if x is None:
            return d
        d = x if d is None else pd.concat([d, x[x.index > d.index[-1]]])
        assert d.index.max() < end
        return d

    def fund(p: str):
        f = C.binance_funding(p, end)
        if not top_up or p not in live:
            return f
        d = C.perp_daily(p, end)
        pf = d.index[0] if d is not None else pd.Timestamp(live[p]["onboardDate"], unit="ms", tz="UTC").floor("D")
        if pf < FUND_FROM or (f is not None and f.index[-1] >= end - pd.Timedelta("2D")):
            return f
        start = f.index[-1] + pd.Timedelta("1ms") if f is not None else pf - pd.Timedelta("1D")
        x = _rest_funding(p, start, end)
        if x is None:
            return f
        return x if f is None else pd.concat([f, x[x.index > f.index[-1]]])

    E, B, fundd, _ = BE.build(end, perps, info, daily, fund)
    bf, BM = S.binance_instances(E, B, fundd)
    PB = S.Panel(bf)
    spot_first = {s: d.index[0] for s in C.spot_symbols() if (d := C.spot_daily(s, end)) is not None}
    first_bin = S.binance_first_bars(E, spot_first)
    ins = pd.read_parquet(C.OUT / "bybit_instruments.parquet")
    launch_from = None if d0 is None else d0 - pd.Timedelta("30D")
    Bb, Fb, _ = BF.fetch_all(ins, end, launch_from)
    yf, YM, YD = S.bybit_instances(ins, Bb, Fb, first_bin, launch_from)
    PY = S.Panel(yf)
    mx = max(PB.df["time"].max(), PY.df["time"].max())
    assert mx < end
    print("GUARD: end", end.date(), "| max bar date used", mx.date(), "| first decision day", None if d0 is None else d0.date(),
          "| Binance rows", PB.n, "Bybit rows", PY.n, flush=True)
    YD.to_csv(out / "bybit_dropped.csv", index=False)
    YM.to_csv(out / "bybit_groups.csv", index=False)
    BM.to_csv(out / "binance_groups.csv", index=False)
    if d0 is not None:                 # data sanity on the evaluated window: bars, flat bars, zero-volume bars by year
        for name, P in (("Binance perps", PB), ("Bybit perps", PY)):
            w = P.df[P.df["time"] >= d0]
            y = w["time"].dt.year
            print("sanity", name, {int(k): [int((y == k).sum()), int(((w.high == w.low) & (y == k)).sum()),
                                           int(((w.qv <= 0) & (y == k)).sum())] for k in sorted(set(y))})
    res = S.evaluate(PB, BM, PY, YM, out, None if d0 is None else C.day_of(d0))
    return res


def table(res: dict) -> str:
    cols = ["trades", "entry_days", "coins", "listings", "win", "exp_r", "exp_r_flat", "exp_r_2x", "pf", "t_day",
            "wo_best3_coins", "open_at_cut", "exp_r_wo_open_at_cut"]
    lines = ["group | " + " | ".join(cols) + " | every-day ctrl | same-day ctrl (mean, rule beats %) | by year"]
    for g, v in res.items():
        ce, cs = v.get("ctrl_every_day", {}), v.get("ctrl_same_day", {})
        lines.append(f"{g} | " + " | ".join(str(v.get(c)) for c in cols)
                     + f" | {ce.get('trades')} tr {ce.get('exp_r')} | {cs.get('draw_mean')} {cs.get('rule_beats_pct')}"
                     + f" | {v.get('by_year')}")
    return "\n".join(lines)
