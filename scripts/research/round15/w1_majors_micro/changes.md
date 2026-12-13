# Round 15 W1: changes for the lead

**No strategy, config or bot change.** No W1 version passed design AND validation, so nothing goes to the paper route
(`config/risk.yaml → paper_route`). Every evidence line below is from this folder; "design" = in-sample (before
2023-01-01), "validation" = 2023-01-01..2026-12-10, read once per finalist.

## 1. Crypto research ledger, Table A rows to add (vault/30-Research/Crypto research ledger.md)

| ID | Idea | Side | Data | Windows read | Headline numbers | Verdict |
|---|---|---|---|---|---|---|
| R15-W1-1 | F1 OI flush: 30-min OI fall >= 4 robust sigma with a 1.5 x ATR1h price move, rebound long / squeeze-fade short, 4h hold; market, limit, stop entries; wide-stop retry (V01-V06, V25). Parent A06/A28 (price-only); new: 5-min open interest | both | Binance perp 1m + 5-min metrics (BTC 2020-09, ETH 2021-12) | design only | 7 versions, design -0.11R to -0.29R, PF 0.56-0.76; 4h gross drift after the long signal +0.22% BTC, -0.39% ETH; 65-69% of signals breach a 0.75 ATR stop within 4h (50% for any decision) | fails design (List F4: the post-flush move is smaller than costs plus stop noise) |
| R15-W1-2 | F2 taker absorption: 60-min taker-buy share z <= -2 with price not lower (or mirror), 4h hold; 3 entries + wide stop (V07-V12, V26) | both | 1m taker-buy quote 2020-2022 | design only | 7 versions, design -0.05R to -0.41R; 4h gross drift about 0 (-0.02% long) | fails design (no effect at a 60-minute horizon; literature puts order-flow effects at seconds to minutes) |
| R15-W1-3 | F3c OI-confirmed 6h range break: fresh break, 60-min OI z >= 2, taker share z agrees, continuation 8h hold (V13-V16, V21-V24, V27, V30). Parent A07 (price-only breakouts) | both | as R15-W1-1 | design; validation ONE read for V30 and V23 (+ their no-gate twins V27, V13) | Long only positive: V13 +0.079R design; V30 (bear+mixed gate, 1.5 ATR stop) design +0.225R (204 tr, PF 1.55, 2x +0.131R) -> validation -0.007R (328 tr, PF 0.99, 2x -0.159R; gross +0.091R a trade, costs 0.098R; beats both random controls, p95 -0.046R / -0.056R); V23 design +0.198R -> validation -0.026R (367 tr, 2x -0.306R); no-gate twins V27 -0.032R (781 tr), V13 -0.092R (850 tr) | fails validation (List F7 training gains vanish, F1 regime: design is mostly 2022) |
| R15-W1-4 | F3f covering-break fade: fresh 6h break with 60-min OI z <= -2, fade 4h (V17-V20, V28, V29) | both | as R15-W1-1 | design only | 6 versions, design -0.06R to -0.16R | fails design (F4) |
| R15-W1-5 | F4 volatility gate ATR1h >= 0.42% (3 x the 0.14% round trip) on V13 (V21) | long | as above | design only | open 94-99% of design time, so it barely binds; V13 +0.079R -> +0.055R | no help |

## 2. Data notes for ledger Table D (Binance futures metrics archive)
- `futures/um/daily/metrics/ETHUSDT/` starts 2021-12-01 (2020-09..2021-11 return 404, probed 2026-12-13); fetched
  2021-12-01..2026-12-10 here (528,628 rows, 140 rows missing) to `scripts/research/round15/w1_majors_micro/data/`.
  BTC extended 2026-11-01..12-10 (11,520 rows).
- A metrics row is the open interest AT its stamp: |change T-5 -> T| correlates 0.20 (BTC) / 0.46 (ETH) with the
  price move over [T-5, T] against 0.10 / 0.20 for the next 5 minutes (sanity.json).
- Archive faults: BTCUSDT 2021-05-22 05:15-05:35 (OI 27,942 -> 2,772 -> back), ETHUSDT 2026-10-15 10:55-12:50 (two
  series interleaved, about 2.31M and 1.90M). Causal mask used: a 5-minute OI change > 10% while price moved < 2% is
  a fault; no OI signal for 3 hours after one. Robust (median-based) scales keep faults from inflating z-scores.

## 3. DSL (only if the lead wants OI rules later; no passing rule needs it today)
`oi_z(n, days=30)`: open-interest change over the last n bars divided by 1.4826 x the median absolute n-bar change
over the prior `days` days (current bar excluded), reading only metrics rows stamped at or before the bar's open
minus one metrics period. Inputs: the Binance `metrics` archive / `openInterestHist` 5m. NaN while a fault row (rule
above) lies in the last 3 hours. Causality test: compute on the full frame and on the frame truncated at a random bar
t; values at t must match (as `causal.py` here does for every feature).

## 4. Harness notes
- Walker reconciled: max |R gap| 2e-16 against round 13's `lib.walk` (400 random plans) and 2e-12 against the
  official engine (423 trades, BTC 1h 2024); limit fill-through and stop-entry paths checked on hand-made bars.
- Bug found and fixed in this folder before its result was used: the round 2 combination step did not carry the stop
  width (V30 first ran as a copy of V23); re-run with the wide stop.
- Runs were slow because the machine was out of memory (13.0 of 14.3 GB swap used by other workstreams).

## 5. Where the report is
`report.md` could not be written: the harness refuses report files from a subagent. Its full text is in the W1
hand-back message. The generated tables are in this folder:
- `out/tables.md`: every version on design.
- `out/val_table.md`: validation, Monte Carlo and the demo account.
- `out/*.json`: raw numbers.
- `out/trades/*.parquet`: every trade.
