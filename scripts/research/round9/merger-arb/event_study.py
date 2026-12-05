"""Step 3: the event study on the DESIGN set (statement announced 2018-01-01 or later). Rules are in study_lib.py and were fixed before any run.
Holdout events (statement before 2018-01-01) are never read here: their tickers are not even downloaded unless they are also design tickers.
usage: python event_study.py            (needs network for Yahoo; writes to data/results/research/round9/merger-arb/)
"""
from __future__ import annotations
import sys
from pathlib import Path
import pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent))
import study_lib as L

OUT = L.REPO / "data/results/research/round9/merger-arb"
CACHE = OUT / "bars_cache"

def load_events(which: str) -> pd.DataFrame:
    ev = pd.read_csv(OUT / "events.csv")
    for c in ("first_disclosed", "stmt_date", "stmt_date_derived", "period_start", "period_end", "payment_date", "cancel_date"):
        ev[c] = pd.to_datetime(ev[c], errors="coerce")
    ev["eff_stmt"] = ev["stmt_date"].fillna(ev["stmt_date_derived"])
    ev["stmt_basis"] = ev["stmt_date"].notna().map({True: "confirmed", False: "derived"})
    ev.loc[ev.eff_stmt.isna(), "stmt_basis"] = "none"
    ev["window"] = ev["eff_stmt"].map(lambda d: "undated" if pd.isna(d) else ("design" if d >= L.DESIGN_START else "holdout"))
    return ev[ev.window == which].copy()

def bars_for(tickers, start: str):
    """(idx_bars, yahoo_bars): both cached as CSV so a rerun makes no network calls."""
    CACHE.mkdir(parents=True, exist_ok=True); (CACHE / "idx").mkdir(exist_ok=True); (CACHE / "yahoo").mkdir(exist_ok=True)
    idx, yh = {}, {}
    for t in sorted(set(tickers)):
        for src, store, fn in (("idx", idx, lambda t: L.fetch_idx_bars(t)), ("yahoo", yh, lambda t: L.fetch_bars(t, start, "2026-12-06"))):
            p = CACHE / src / (f"{t}.csv" if src == "idx" else f"{t}_{start[:4]}.csv")
            if p.exists() and p.stat().st_size > 0: b = pd.read_csv(p, index_col=0, parse_dates=True)
            else:
                b = fn(t); (b if len(b) else pd.DataFrame({"Close": []})).to_csv(p)
            store[t] = b if len(b) else pd.DataFrame()
    return idx, yh

def report(ev: pd.DataFrame, res: pd.DataFrame, tag: str) -> None:
    res.to_csv(OUT / f"event_returns_{tag}.csv", index=False)
    rows = [{"variant": name, **L.table(res, col, days)} for name, col, days in (("exit A tender", "net_a", "days_a"), ("exit B market sell", "net_b", "days_b"),
            ("exit A, 1-tick slippage", "net_a_tick", "days_a"), ("exit B, 1-tick slippage", "net_b_tick", "days_b"))]
    pd.DataFrame(rows).to_csv(OUT / f"summary_{tag}.csv", index=False)
    for col, days, nm in (("net_a", "days_a", "A"), ("net_b", "days_b", "B")):
        if (res.status == "trade").any(): L.by_year(res, col, days).to_csv(OUT / f"by_year_{tag}_exit{nm}.csv", index=False)
    res["status"].value_counts().rename_axis("status").reset_index(name="n").to_csv(OUT / f"status_counts_{tag}.csv", index=False)
    print(tag, "events", len(ev), "| status:", res["status"].value_counts().to_dict())
    for r in pd.read_csv(OUT / f"summary_{tag}.csv").itertuples():
        if getattr(r, "n", 0): print(f"  {r.variant:26s} n={int(r.n)} win={r.win_rate:.0%} mean={r.mean_net:+.2%} median={r.median_net:+.2%} worst={r.worst:+.2%} ann/capital-day={r.annualised_per_capital_day:+.0%} mean days={r.mean_days:.0f}")

def main() -> None:
    ev = load_events("design")
    need = ev.dropna(subset=["offer_price", "period_end"])
    print("design events", len(ev), "| with price and period end", len(need), "| missing fields", len(ev) - len(need))
    idx_bars, yh_bars = bars_for(need.ticker, "2017-11-01")
    # sanity first (both sources, design window): flat bars (O=H=L=C), zero volume, zero opens, by year
    for src, bars in (("yahoo", yh_bars), ("idx", idx_bars)):
        san = pd.concat({t: L.sanity(b.loc[b.index >= "2018-01-01"]) for t, b in bars.items() if len(b)}, names=["ticker", "year"]).reset_index()
        san.to_csv(OUT / f"bar_sanity_{src}_by_ticker_year.csv", index=False)
        tot = san.groupby("year")[["bars", "flat", "zero_vol", "zero_open"]].sum(); tot.to_csv(OUT / f"bar_sanity_{src}_by_year.csv")
        print(f"bar sanity {src}:\n", tot.to_string())
    # Yahoo adjustment check: share of Yahoo closes (design window) that sit off the tick grid
    ys = pd.concat([b.loc[b.index >= "2018-01-01", ["Close"]].assign(ticker=t) for t, b in yh_bars.items() if len(b)])
    off = ~ys.Close.map(L.on_tick_grid); print("yahoo closes off the tick grid:", int(off.sum()), "of", len(ys), "| tickers with any:", ys[off].ticker.nunique(), "of", ys.ticker.nunique())
    ys.assign(off_tick=off).groupby("ticker").off_tick.mean().rename("share_off_tick").to_csv(OUT / "yahoo_off_tick_share_by_ticker.csv")
    need = need.assign(stmt_date=need.eff_stmt)               # confirmed statement date, else the derived one (flagged in stmt_basis)
    res = L.run(need, idx_bars, yh_bars)
    for c in ("stmt_basis", "type", "confidence", "acquirer", "target", "era"):
        res[c] = need[c].values
    res["period_end"] = need.period_end.dt.date.values
    miss = ev[~ev.index.isin(need.index)][["ticker", "stmt_basis", "type", "confidence"]].assign(status="missing_price_or_period")
    report(ev, res, "design")
    pd.concat([res, miss], ignore_index=True).to_csv(OUT / "event_returns_design_with_missing.csv", index=False)

if __name__ == "__main__":
    main()
