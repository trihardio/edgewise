"""Data sanity before trusting the design table (bars < 2024-07-01 only).

  1. bars by source and year: daily bars, flat bars (high == low), zero-volume bars, partial days (Binance: < 24 traded hours)
  2. the listing-day bar: its high/low range against the median range of age 10-24 bars
  3. funding: coverage of the trades, extreme settlements (|rate| >= 0.5%) inside trades, funding per trade
  4. Binance funding archive against the REST series (fapi/v1/fundingRate) on three perp-only coins' first 30 days
  5. Bybit against Binance perp closes on the same coin-days (coins on both)

  .venv/bin/python -I scripts/research/round8/listing-coverage/sanity.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as C  # noqa: E402
import net  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402


def by_year(d: pd.DataFrame, vol: str) -> dict:
    y = d.index.year
    return {int(k): [int((y == k).sum()), int(((d.high == d.low) & (y == k)).sum()), int(((d[vol] <= 0) & (y == k)).sum())]
            for k in sorted(set(y))}


def first_day(groups: pd.DataFrame, bars: pd.DataFrame, keycol: str, prefix: str) -> dict:
    rng0, rngw = [], []
    for r in groups.itertuples():
        d = bars[bars[keycol] == r.key[len(prefix):]]
        if d.empty:
            continue
        age = (d.index - pd.Timestamp(r.listing)).days
        rr = (d.high / d.low - 1)
        if (age == 0).any():
            rng0.append(float(rr[age == 0].iloc[0]))
        w = rr[(age >= 10) & (age <= 24)]
        if len(w):
            rngw.append(float(w.median()))
    return {"n": len(rng0), "listing_day_range_median_pct": round(100 * float(np.median(rng0)), 1),
            "age10_24_range_median_pct": round(100 * float(np.median(rngw)), 1)}


def funding_in_trades(trades: pd.DataFrame, fund: dict[str, pd.Series], bars_end: dict) -> dict:
    tot, ext, mx, n = [], 0, 0.0, 0
    for t in trades.itertuples():
        f = fund.get(t.key)
        if f is None:
            continue
        e = pd.Timestamp(t.entry)
        x = f[(f.index >= e) & (f.index < e + pd.Timedelta(days=int(t.days) + 1))]
        n += 1
        tot.append(100 * float(x.sum()))
        ext += int((x.abs() >= 0.005).sum())
        mx = max(mx, float(x.abs().max()) if len(x) else 0.0)
    a = np.asarray(tot)
    return {"trades_with_series": n, "funding_received_pct_mean": round(float(a.mean()), 3),
            "median": round(float(np.median(a)), 3), "share_paid_by_short": round(float((a < 0).mean()), 3),
            "settlements_abs_ge_0.5pct": ext, "max_abs_rate_pct": round(100 * mx, 3)}


def main():
    BG = pd.read_csv(C.OUT / "binance_groups.csv", parse_dates=["listing", "first_binance"])
    YG = pd.read_csv(C.OUT / "bybit_groups.csv", parse_dates=["listing", "first_binance"])
    B = pd.read_parquet(C.OUT / "binance_perp_1d.parquet")
    Y = pd.read_parquet(C.OUT / "bybit_bars_1d.parquet")
    assert B.index.max() < C.CUT and Y.index.max() < C.CUT
    print("max dates used", B.index.max().date(), Y.index.max().date())
    perp_only = BG[BG["sub"].isin(["no_spot", "spot_later"])]
    Bg = B[B.perp.isin(BG[BG.group == "B-perp-first"].key.str[2:])]
    print("1. Binance perp-first coins, [bars, flat, zero-volume] by year", by_year(Bg, "quote_volume"),
          "| days with < 24 traded hours:", int((Bg.hours < 24).sum()), "of", len(Bg))
    Yg = Y[Y.symbol.isin(YG.key.str[2:])]
    print("1. Bybit group perps, [bars, flat, zero-volume] by year", by_year(Yg, "volume"))
    print("2. listing-day bar, Binance perp-first:", first_day(BG[BG.group == "B-perp-first"], B, "perp", "B:"))
    print("2. listing-day bar, Bybit new:", first_day(YG[YG.group == "Y-new"], Y, "symbol", "Y:"))
    # 3. funding inside the trades (real series)
    import study  # noqa: E402  (for the panels' exit bars)
    fund = {}
    for k in BG.key:
        f = C.binance_funding(k[2:])
        if f is not None:
            fund[k] = f
    F = pd.read_parquet(C.OUT / "bybit_funding.parquet")
    F = F[F.index < C.CUT]
    for s, g in F.groupby("symbol"):
        fund["Y:" + s] = g["rate"].sort_index()
    for name in ("B-perp-first", "B-perp-only", "Y-new", "Y-new-bybit-first", "Y-old"):
        t = pd.read_csv(C.OUT / f"trades_{name}.csv")
        t["days"] = 60      # upper bound of the hold; exact exits are in the simulator, this bounds the window
        print(f"3. funding settled over entry .. entry+60d (upper bound), {name}:", funding_in_trades(t, fund, {}))
    # 4. Binance archive vs REST, first 30 days of three perp-only coins
    for p in ("BIGTIMEUSDT", "TOKENUSDT", "ONDOUSDT"):
        pf = pd.Timestamp(perp_only[perp_only.key == "B:" + p].listing.iloc[0])
        s, e = int(pf.timestamp() * 1000), int((pf + pd.Timedelta("30D")).timestamp() * 1000)
        j = net.get_json(f"https://fapi.binance.com/fapi/v1/fundingRate?symbol={p}&startTime={s}&endTime={e}&limit=1000")
        rest = pd.Series({pd.Timestamp(x["fundingTime"], unit="ms", tz="UTC").floor("min"): float(x["fundingRate"]) for x in j})
        arc = C.binance_funding(p)
        arc = arc[(arc.index >= pf) & (arc.index < pf + pd.Timedelta("30D"))]
        arc.index = arc.index.floor("min")
        m = pd.concat([arc.rename("a"), rest.rename("r")], axis=1)
        print(f"4. {p} funding first 30 days: archive {len(arc)} REST {len(rest)} both {int(m.dropna().shape[0])}"
              f" max|diff| {float((m.a - m.r).abs().max()):.2e} | archive max|rate| {100 * float(arc.abs().max()):.3f}%")
    # 5. Bybit vs Binance closes, same coin-days
    bmap = {}
    for r in BG.itertuples():
        bmap.setdefault(r.coin, r.key[2:])
    dev, n = [], 0
    for r in YG.itertuples():
        bp = bmap.get(r.coin)
        if bp is None:
            continue
        yb = Y[Y.symbol == r.key[2:]]["close"]
        bb = B[B.perp == bp]["close"]
        j = pd.concat([yb.rename("y"), bb.rename("b")], axis=1).dropna()
        if len(j) < 5:
            continue
        lr = np.log10(j.y / j.b)
        dev.append(np.abs(lr - lr.median()))
        n += 1
    d = np.concatenate([x.to_numpy() for x in dev])
    print(f"5. Bybit vs Binance closes: {n} coins, {len(d)} coin-days, share off by > 2%: {100 * float((d > np.log10(1.02)).mean()):.2f}%,"
          f" > 5%: {100 * float((d > np.log10(1.05)).mean()):.2f}%")


if __name__ == "__main__":
    main()
