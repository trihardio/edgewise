"""Task 5: universe.csv (one row per exchange and symbol) and pit_rank.parquet (monthly liquidity ranks, point in time).

Series used by the tests: the Binance bars for every Binance coin (a coin on both exchanges is listed once for testing:
its Bybit row has use_series = False); Bybit bars only for Bybit-only coins. Dead = last traded bar (volume > 0 and
high > low) more than 30 days before the panel end (2026-12-01 exclusive). The archive keeps writing flat zero-volume bars
for months or years after a delisting, so `last_bar` of a dead coin sits at the panel end; always cut at `last_traded_bar`.

  .venv/bin/python -I scripts/research/round16/p2_data/s5_universe.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as c  # noqa: E402
from s3b_bybit_fetch import bybit_base  # noqa: E402

PANEL_END = pd.Timestamp("2026-12-01", tz="UTC")
H = c.HERE
YEARS = list(range(2019, 2027))


def n_rows(path: Path) -> int:
    return len(pd.read_parquet(path, columns=["close"])) if path.exists() else 0


def daily_qv(path: Path) -> pd.Series:
    d = pd.read_parquet(path, columns=["quote_volume"])["quote_volume"]
    return d.resample("1D").sum()


def main() -> None:
    inv = pd.read_csv(H / "inventory.csv")
    inv["not_a_coin"] = inv["class"].eq("not_coin")  # crypto_universe.not_a_coin OR a TradFi / index contract (s1b_gaps.py)
    inv["not_a_coin_reason"] = inv["reason"].where(inv["not_a_coin"], "")
    san = pd.read_csv(H / "sanity_symbols.csv", parse_dates=["first_bar", "last_bar", "first_traded", "last_traded"])
    s1h = san[san.interval == "1h"].set_index(["exchange", "symbol"])
    bz = pd.read_csv(H / "bybit" / "perps_classified.csv", parse_dates=["launchTime", "deliveryTime"])
    ren = pd.read_csv(H / "bybit" / "renamed.csv") if (H / "bybit" / "renamed.csv").exists() else pd.DataFrame(columns=["bybit_symbol", "best_binance"])
    renamed = dict(zip(ren.bybit_symbol, ren.best_binance))
    ei = json.loads((H / "binance_exchangeinfo.json").read_text())
    rows, qv_daily, trim = [], {}, {}

    def fill(row: dict, ex: str, sym: str) -> None:
        f1 = H / ex / "1h" / f"{sym}.parquet"
        f15 = H / ex / "15m" / f"{sym}.parquet"
        row["bars_1h"], row["bars_15m"] = n_rows(f1), n_rows(f15)
        ff = H / ex / "funding" / f"{sym}.parquet"
        row["has_funding"] = ff.exists()
        row["funding_rows"] = n_rows_f(ff)
        if (ex, sym) in s1h.index:
            r = s1h.loc[(ex, sym)]
            row.update({"first_bar": r.first_bar, "last_bar": r.last_bar, "first_traded_bar": r.first_traded,
                        "last_traded_bar": r.last_traded, "dead_tail_bars_1h": int(r.dead_tail_bars),
                        "zero_vol_inside_1h": int(r.zero_vol_inside), "longest_gap_bars_1h": int(r.longest_gap_bars),
                        "traded_bars_1h": int(r.traded_bars)})
            row["dead"] = bool(pd.notna(r.last_traded) and r.last_traded < PANEL_END - pd.Timedelta(days=30))
        if f1.exists():
            q = daily_qv(f1)
            qv_daily[(ex, sym)] = q
            qq = q[q > 0]
            for y in YEARS:
                v = qq[qq.index.year == y]
                row[f"qv_{y}"] = float(v.median()) if len(v) else np.nan

    def n_rows_f(p: Path) -> int:
        return len(pd.read_parquet(p)) if p.exists() else 0

    # Binance rows
    for r in inv[inv["kind"] == "usdt_perp"].itertuples():
        ex = "binance"
        info = ei.get(r.symbol, {})
        row = {"exchange": ex, "symbol": r.symbol, "coin": r.norm_base, "not_a_coin": bool(r.not_a_coin),
               "odd_id": bool(r.odd_id), "not_a_coin_reason": r.not_a_coin_reason if isinstance(r.not_a_coin_reason, str) else "", "status_now": info.get("status", "delisted/not in exchangeInfo"),
               "underlying_type": info.get("underlying", ""), "reused_symbol": bool(r.reused_symbol),
               "archive_first_month": r.arch_first, "archive_last_month": r.arch_last,
               "listed_on_both": False, "use_series": not bool(r.not_a_coin)}
        if not r.not_a_coin:
            fill(row, ex, r.symbol)
        rows.append(row)
    # Bybit rows
    for r in bz.itertuples():
        ex = "bybit"
        both = bool(r.on_binance) or r.symbol in renamed
        row = {"exchange": ex, "symbol": r.symbol, "coin": r.base, "not_a_coin": bool(r.not_a_coin), "odd_id": False,
               "status_now": r.status, "underlying_type": r.symbolType or "coin", "reused_symbol": False,
               "bybit_launch": r.launchTime, "bybit_delivery": r.deliveryTime, "listed_on_both": both,
               "rename_of_binance": renamed.get(r.symbol, ""), "use_series": bool((not r.not_a_coin) and (not both))}
        if row["use_series"]:
            fill(row, ex, r.symbol)
        rows.append(row)
    u = pd.DataFrame(rows)
    # binance rows: coin also on bybit
    bybit_coins = set(bz.loc[~bz.not_a_coin, "base"])
    bcoin = u.exchange.eq("binance")
    u.loc[bcoin, "listed_on_both"] = u.loc[bcoin, "coin"].map(lambda b: bybit_base(b + "USDT") in bybit_coins)
    ren_binance = set(ren.best_binance)
    u.loc[bcoin & u.symbol.isin(ren_binance), "listed_on_both"] = True
    # Bybit launch earlier than the Binance first bar, per coin
    bl = bz.assign(coin=bz.base).groupby("coin").launchTime.min()
    gap = []
    for r in u[bcoin].itertuples():
        t = bl.get(bybit_base(r.coin + "USDT"))
        gap.append(((r.first_traded_bar - t).days if (t is not None and pd.notna(t) and pd.notna(r.first_traded_bar)) else np.nan))
    u.loc[bcoin, "bybit_launch_days_before_binance_first_bar"] = gap
    # exclusion suggestions (see README)
    why = []
    for r in u.itertuples():
        if r.not_a_coin:
            why.append("not a coin (stable, gold, wrapped, leveraged, ratio, TradFi or index)")
        elif not r.use_series:
            why.append("")
        elif pd.isna(getattr(r, "traded_bars_1h", np.nan)) or r.traded_bars_1h < 720:
            why.append("under 30 days of traded bars")
        else:
            why.append("")
    u["exclude_suggested"] = [bool(x) for x in why]
    u["exclude_reason"] = why
    u["bybit_only"] = u.exchange.eq("bybit") & u.use_series
    u["tests_use"] = np.where(u.use_series, u.exchange, np.where(u.listed_on_both & ~u.not_a_coin, "binance", ""))  # the series a test reads
    u.to_csv(H / "universe.csv", index=False)

    # point-in-time ranks
    use = u[u.use_series & ~u.not_a_coin & u.bars_1h.gt(0)]
    D = pd.DataFrame({(r.exchange, r.symbol): qv_daily[(r.exchange, r.symbol)] for r in use.itertuples()})
    D = D.where(D > 0)
    # cut every coin at its last traded bar (a delisted coin's flat tail has no volume anyway) and the panel end
    out = []
    months = pd.date_range(pd.Timestamp("2020-02-01", tz="UTC"), PANEL_END, freq="MS")
    for m in months:
        w = D.loc[(D.index >= m - pd.Timedelta(days=30)) & (D.index < m)]
        n = w.notna().sum()
        med = w.median()
        ok = n >= 15
        rk = med[ok].rank(ascending=False, method="first")
        for (ex, sym), rank in rk.items():
            out.append((m, ex, sym, float(med[(ex, sym)]), int(n[(ex, sym)]), int(rank)))
    pr = pd.DataFrame(out, columns=["month", "exchange", "symbol", "median_qv_30d", "n_days", "rank"])
    pr["tier"] = pd.cut(pr["rank"], [0, 40, 100, 250, 10**6], labels=["1-40", "41-100", "101-250", "251+"]).astype(str)
    pr["month"] = pr["month"].dt.as_unit("us")
    pr.to_parquet(H / "pit_rank.parquet")
    print(len(u), "universe rows;", len(pr), "rank rows;", pr.groupby("month").size().max(), "max coins in a month")


if __name__ == "__main__":
    main()
