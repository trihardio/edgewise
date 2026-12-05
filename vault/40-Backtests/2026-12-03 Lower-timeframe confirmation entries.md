---
type: backtest
date: 2026-12-03
strategies: [crypto-trend-donchian-v3, crypto-trend-donchian, crypto-squeeze-breakout, crypto-crash-rebound-v2, ict-sweep-cisd-poi-v2]
symbols: [BINANCE:BTCUSDT, BINANCE:ETHUSDT, BINANCE:SOLUSDT]
verdict: fail (one pooled pass: crypto-trend-donchian-v5)
---
# Lower-timeframe confirmation entries (2026-12-03)

Rassam asked for sniper entries with smaller stops and higher R:R, win rate and profit. The limit entries failed
([[2026-12-03 Sniper limit entries and the bot guard]]). This run tests the other sniper idea: wait for a confirmation
on a lower timeframe after the signal, then enter with a stop under the lower-timeframe structure.

## What was run
- **`entry.confirm`** (new in `backtest/engine.py`, docs/strategy-dsl.md): after the signal bar closes, only
  lower-timeframe bars that open at or after that close count. On the first one whose trigger is true at its close,
  the trade enters at the next lower-timeframe open (with slippage). The stop comes from the lower-timeframe bars and is
  never wider than the signal's stop. The target keeps the signal's price (these daily strategies have none).
  Cancelled if the signal's stop or target trades first, or after `within_bars` bars without a trigger.
- **Causality:** `tests/test_strategy_engine.py::test_confirm_never_fills_on_a_trigger_before_the_signal_close`.
  A trigger inside the signal bar never fills. With the search moved to start at the signal bar's open (a deliberate
  lookahead), that test fails; restored, it passes.
- **Variants** (fixed before the run, not tuned). Triggers: `bos_up(3)` / `bos_down(3)` (close through the last
  confirmed swing) or `cisd_bull(1)` / `cisd_bear(1)`. Stop: `close - lowest(low, N) + 0.1 * atr(14)` (shorts
  mirrored).
  - Daily strategies: 4h, wait 6 bars, N = 6; or 1h, wait 24 bars, N = 12.
  - ICT 1h: 15m, wait 8 bars, N = 8; or 5m, wait 24 bars, N = 12.
- **Setup:** each strategy's own timeframe and start, on BTC, ETH and SOL. In sample = first 70% of bars, out of
  sample = last 30% (`service.run_backtest`, costs as configured, 2x cost stress for the gates). OOS cuts:
  2024-03-31 (2018 start), 2024-07-18 (Donchian, 2019 start), 2025-01-11 (SOL, from 2020-08-11), 2025-06-12 (ICT).
  Lower-timeframe bars were fetched once: 4h and 1h from 2018-01-01, 15m and 5m from 2022-01-01. Script: session
  scratch `confirm_sweep.py`, `agg.py`. The plain rows match the sniper note exactly.
- **Binance history:** 5m, 15m, 1h and 4h spot bars go back to 2017-08-17 for BTCUSDT and ETHUSDT, and to 2020-08-11
  for SOLUSDT (first kline from Binance).

How to read the tables: totals add the three coins. "Avg ret" = mean compounded return per coin. "Worst DD" = the
worst coin. "BE win" = break-even win rate from the average win and loss in R. "Tr/yr" = trades a year, three coins
together. **R is the smaller stop, so ΣR and BE win cannot be compared with plain.** Compare return and drawdown.

### In sample
| Strategy | Variant | Trades | Win | ΣR | Avg ret | Worst DD | BE win | Tr/yr |
|---|---|---|---|---|---|---|---|---|
| Trend Donchian v3 | plain | 62 | 46.8% | 228.2 | 82.5% | -16.6% | 10% | 11.3 |
| Trend Donchian v3 | 4h-bos | 24 | 33.3% | 64.9 | 21.8% | -13.4% | 9% | 4.4 |
| Trend Donchian v3 | 4h-cisd | 56 | 39.3% | 212.6 | 55.5% | -15.1% | 8% | 10.2 |
| Trend Donchian v3 | 1h-bos | 70 | 25.7% | 393.8 | 59.9% | -20.4% | 4% | 12.4 |
| Trend Donchian v3 | 1h-cisd | 88 | 23.9% | 593.4 | 77.4% | -21.9% | 3% | 16.0 |
| Trend Donchian | plain | 66 | 48.5% | 125.0 | 45.9% | -10.4% | 13% | 12.8 |
| Trend Donchian | 4h-bos | 31 | 41.9% | 98.0 | 33.7% | -20.0% | 10% | 6.2 |
| Trend Donchian | 4h-cisd | 66 | 36.4% | 239.4 | 98.7% | -16.8% | 8% | 12.8 |
| Trend Donchian | 1h-bos | 83 | 24.1% | 450.2 | 198.2% | -24.2% | 4% | 15.9 |
| Trend Donchian | 1h-cisd | 116 | 20.7% | 582.2 | 250.7% | -29.3% | 4% | 22.5 |
| Squeeze Breakout | plain | 37 | 45.9% | 32.9 | 11.4% | -7.2% | 21% | 6.7 |
| Squeeze Breakout | 4h-bos | 12 | 41.7% | 22.1 | 6.4% | -10.4% | 16% | 2.3 |
| Squeeze Breakout | 4h-cisd | 28 | 35.7% | 63.0 | 15.7% | -15.9% | 12% | 4.9 |
| Squeeze Breakout | 1h-bos | 33 | 21.2% | 106.5 | 12.7% | -18.5% | 5% | 5.9 |
| Squeeze Breakout | 1h-cisd | 45 | 24.4% | 146.5 | 20.1% | -21.5% | 6% | 8.0 |
| Crash Rebound v2 | plain | 27 | 48.1% | -1.8 | -0.6% | -6.1% | 52% | 5.1 |
| Crash Rebound v2 | 4h-bos | 2 | 0.0% | -2.1 | -0.7% | -1.3% | – | 0.4 |
| Crash Rebound v2 | 4h-cisd | 17 | 41.2% | -3.4 | -1.1% | -3.8% | 54% | 3.3 |
| Crash Rebound v2 | 1h-bos | 17 | 41.2% | -4.4 | -1.4% | -3.8% | 55% | 3.3 |
| Crash Rebound v2 | 1h-cisd | 25 | 40.0% | -9.1 | -2.6% | -6.0% | 61% | 4.6 |
| ICT Sweep CISD POI v2 | plain | 2046 | 47.1% | -398.9 | -41.9% | -53.6% | 57% | 594.0 |
| ICT Sweep CISD POI v2 | 15m-bos | 1009 | 45.8% | -259.9 | -32.0% | -40.4% | 58% | 293.0 |
| ICT Sweep CISD POI v2 | 15m-cisd | 2306 | 46.7% | -698.6 | -55.8% | -71.7% | 61% | 669.5 |
| ICT Sweep CISD POI v2 | 5m-bos | 2394 | 43.9% | -1019.9 | -64.1% | -80.5% | 63% | 695.1 |
| ICT Sweep CISD POI v2 | 5m-cisd | 3638 | 39.4% | -2174.8 | -85.0% | -90.1% | 66% | 1056.3 |

### Out of sample
| Strategy | Variant | Trades | Win | ΣR | Avg ret | Worst DD | BE win | Tr/yr | Verdicts (3 coins) | Fills / signals |
|---|---|---|---|---|---|---|---|---|---|---|
| Trend Donchian v3 | plain | 30 | 30.0% | 4.7 | 1.4% | -5.1% | 26% | 12.3 | iterate 3 | – |
| Trend Donchian v3 | 4h-bos | 5 | 20.0% | 3.9 | 0.5% | -3.3% | 12% | 2.2 | iterate 3 | 29/222 |
| Trend Donchian v3 | 4h-cisd | 24 | 29.2% | 3.9 | 1.4% | -5.2% | 25% | 9.9 | iterate 3 | 80/121 |
| Trend Donchian v3 | 1h-bos | 28 | 28.6% | 9.5 | 1.7% | -5.7% | 22% | 11.6 | iterate 3 | 98/145 |
| Trend Donchian v3 | 1h-cisd | 30 | 30.0% | 4.3 | 3.9% | -5.6% | 27% | 12.3 | iterate 3 | 118/121 |
| Trend Donchian | plain | 30 | 43.3% | -0.5 | -0.2% | -5.1% | 44% | 13.5 | iterate 3 | – |
| Trend Donchian | 4h-bos | 9 | 11.1% | 0.3 | 0.0% | -6.7% | 11% | 4.1 | iterate 3 | 40/262 |
| Trend Donchian | 4h-cisd | 28 | 28.6% | 0.0 | -0.1% | -7.5% | 29% | 12.7 | iterate 3 | 94/150 |
| Trend Donchian | 1h-bos | 30 | 30.0% | 10.1 | 3.3% | -8.2% | 23% | 13.5 | iterate 3 | 113/173 |
| Trend Donchian | 1h-cisd | 33 | 33.3% | 4.1 | 1.4% | -10.6% | 30% | 14.9 | iterate 3 | 149/150 |
| Squeeze Breakout | plain | 12 | 41.7% | 1.9 | 0.6% | -2.6% | 34% | 4.6 | iterate 3 | – |
| Squeeze Breakout | 4h-bos | 0 | – | 0 | 0.0% | 0.0% | – | 0 | iterate 3 | 12/75 |
| Squeeze Breakout | 4h-cisd | 9 | 55.6% | 8.5 | 2.1% | -2.7% | 23% | 3.5 | iterate 3 | 37/60 |
| Squeeze Breakout | 1h-bos | 10 | 50.0% | 8.9 | 2.3% | -2.9% | 29% | 3.9 | iterate 3 | 43/63 |
| Squeeze Breakout | 1h-cisd | 14 | 35.7% | 2.1 | 2.7% | -2.9% | 32% | 5.4 | iterate 3 | 59/59 |
| Crash Rebound v2 | plain | 4 | 75.0% | 3.6 | 1.2% | -1.8% | 41% | 1.8 | iterate 3 | – |
| Crash Rebound v2 | 4h-bos | 0 | – | 0 | 0.0% | 0.0% | – | 0 | iterate 3 | 2/32 |
| Crash Rebound v2 | 4h-cisd | 4 | 75.0% | 2.1 | 0.7% | -2.0% | 50% | 1.8 | iterate 3 | 21/32 |
| Crash Rebound v2 | 1h-bos | 4 | 75.0% | 0.1 | -0.0% | -1.3% | 73% | 1.8 | iterate 3 | 21/32 |
| Crash Rebound v2 | 1h-cisd | 4 | 75.0% | 0.1 | -0.1% | -2.1% | 73% | 1.8 | iterate 3 | 29/33 |
| ICT Sweep CISD POI v2 | plain | 928 | 46.3% | -224.2 | -27.2% | -30.7% | 59% | 629.2 | reject 3 | – |
| ICT Sweep CISD POI v2 | 15m-bos | 431 | 45.2% | -148.8 | -20.5% | -24.5% | 63% | 292.3 | reject 3 | 1440/5498 |
| ICT Sweep CISD POI v2 | 15m-cisd | 951 | 43.4% | -406.3 | -40.1% | -49.9% | 64% | 644.8 | reject 3 | 3257/4879 |
| ICT Sweep CISD POI v2 | 5m-bos | 1038 | 39.6% | -579.1 | -50.7% | -58.0% | 66% | 703.4 | reject 3 | 3432/5611 |
| ICT Sweep CISD POI v2 | 5m-cisd | 1568 | 34.9% | -1109.6 | -67.6% | -72.2% | 66% | 1063.2 | reject 3 | 5206/5595 |

Fills / signals come from the full run (IS and OOS together). A daily signal that stays true and expires counts again
the next day, so the signal count is higher than the plain trade count.

No run passed the `backtest_gates`: 60 iterate (daily) and 15 reject (ICT). Every daily run failed `min_trades`.
Across the 60 daily runs, gate failures were: min_oos_to_is_ratio 50, min_expectancy_r 33, min_profit_factor 31,
must_survive_2x_costs 16. No variant beat plain out of sample on both return and drawdown while passing the gates,
so no new strategy file was saved.

## What it shows
- **In sample, the win rate falls on every daily variant.** Donchian v3: 46.8% plain, 23.9% to 39.3% confirmed.
  The likely cause: ordinary daily swings reach a stop under the 4h or 1h structure more often. Rassam asked for a
  higher win rate; in sample this gives a lower one. Out of sample only Squeeze rose: 4h-cisd 55.6% and 1h-bos 50.0%,
  against 41.7% plain, on 9 and 10 trades against 12. Every other variant was equal or lower.
- **The bigger returns are mostly bigger positions.** Median stop distance from entry, all trades, three coins:
  - Donchian v3: 7.15% plain, 3.34% with 1h-cisd.
  - Donchian: 13.87% plain, 3.19% with 1h-cisd.
  - Squeeze: 11.11% plain, 3.28% with 1h-cisd.

  At 1% risk the position grows by the same factor, up to `max_position_pct`: 20% on v3 and Squeeze, 100% on Donchian.
  Trend Donchian has the loosest cap. Its 1h-cisd version made 250.7% in sample against 45.9%, but its worst
  drawdown went from -10.4% to -29.3%.
  Out of sample, every daily variant that made more than plain also had a worse drawdown:
  - Donchian v3 1h-cisd: 3.9% vs 1.4%, DD -5.6% vs -5.1%.
  - Donchian 1h-bos: 3.3% vs -0.2%, DD -8.2% vs -5.1%.
  - Squeeze 4h-cisd: 2.1% vs 0.6%, DD -2.7% vs -2.6%. Per coin it lost to plain on SOL (1.3% vs 1.6%), and its ETH
    run failed 2x costs.
  Out-of-sample samples are 4 to 33 trades over three coins: noise-sized.
- **The 4h BOS trigger rarely fires.** It filled 29 of 222 Donchian v3 signals and 2 of 32 Crash Rebound v2 signals;
  most expired inside 6 bars.
- **Crash Rebound v2 gets nothing from it.** Its edge is buying the flush. Waiting for a lower-timeframe turn gave
  -0.1% to 0.7% out of sample against 1.2% plain, on 4 trades each. 4h-bos made no trade.
- **ICT Sweep CISD POI v2 stays a loser.** 15m-bos lost less than plain:
  - Out of sample: -20.5% vs -27.2%, DD -24.5% vs -30.7%.
  - In sample: -32.0% vs -41.9%.
  It takes half the trades, and it still fails PF, expectancy, OOS/IS and 2x costs on every coin. Every 5m variant,
  and 15m-cisd, lost more than plain: smaller stops, costs eating a smaller R, win rate down to 34.9%.
- Same lesson as the limit run: smaller stops do not make a better entry on these strategies. Changing the stop
  changes the position size, and the extra return comes with the extra drawdown.

## Pooled point-in-time test
**Why:** the per-coin gates cannot pass a daily strategy. `metrics.gates` needs 100 out-of-sample trades per run,
and a daily strategy makes about 10 a coin, so every 3-coin run above was "iterate" by construction. The fix is more
evidence, not easier gates. Nothing in `config/risk.yaml` or `metrics.py` was changed.

**How:** the survivorship-free harness from [[2026-11-28 Crypto strategies round 2, survivorship-free]]
(`scripts/research/crypto_pit_data.py`, `crypto_round2.py`: `all_trades`, `member_mask`, `evaluate`).
- **Universe:** all 363 coins ever in the monthly point-in-time top 40 by quote volume, delisted coins included.
  Binance spot archive bars, 2017-08 to 2026-11-27. Entries only in a coin's member months.
- **Engine and costs:** each coin runs on `batch.stock_spec` (swing mode) and `engine.run` at 1x and 2x costs.
- **Split:** the round-2 split, the first 70% of each listing's bars in sample and the last 30% out of sample.
  Coins listed at different times, so the out-of-sample side spans 2019 to 2026, not one period.
- **Pooled figures:** from `batch.detail`, so the gates are `metrics.gates` on all trades together.
- **Demo account:** $10k, 1% risk a trade, 20% max position, 5% max open risk.
- **Monte Carlo:** `backtest.montecarlo.monte_carlo` on the out-of-sample R in exit order, at 1% risk, against
  `monte_carlo_dd95_max_pct`. `metrics.gates` does not check it.
- **Two drawdowns:** the gate's `max_drawdown_pct` is the pooled trade list taken one after another at 1% a trade,
  every signal taken. The demo-account drawdown is a separate figure; it skips trades past the 5% open-risk cap.
- **Trades a year:** all coins together, over the span from the set's first to last entry.

Variants were fixed before the run:
- plain.
- The best confirm variant per strategy from the 3-coin run: Donchian v3 1h-cisd, Donchian 1h-bos, Squeeze 4h-cisd.
  Crash Rebound v2 had none.
- The bot's guard as `exit.manage` (33% at +1R, break-even at +1R, +1R lock at +2R). On Crash Rebound v2 it
  replaces the strategy's own management.

Bars: daily for signals; 4h and 1h archive bars for the confirm variants. 1h was fetched for all 363 member coins
this session, none missing.

| Strategy | Variant | Set | Trades | Win | BE win | Exp R | PF | Demo ret | Demo DD | Tr/yr | 2x-cost R | OOS/IS | MC dd95 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Trend Donchian v3 | plain | IS | 841 | 23.9% | 15% | +0.59 | 1.81 | +371.7% | -24.8% | 127.8 | +0.51 | – | – |
| Trend Donchian v3 | plain | OOS | 193 | 24.9% | 12% | +1.07 | 2.51 | +161.5% | -14.4% | 25.2 | +0.98 | 1.80 | 40.0% |
| Trend Donchian v3 | guard | IS | 1071 | 48.9% | 43% | +0.15 | 1.29 | +106.9% | -19.2% | 162.7 | +0.09 | – | – |
| Trend Donchian v3 | guard | OOS | 244 | 55.3% | 46% | +0.20 | 1.44 | +4.8% | -11.0% | 31.9 | +0.13 | 1.34 | 27.4% |
| Trend Donchian v3 | 1h-cisd | IS | 1065 | 12.9% | 9% | +0.52 | 1.57 | +264.6% | -39.2% | 161.8 | +0.35 | – | – |
| Trend Donchian v3 | 1h-cisd | OOS | 221 | 20.4% | 8% | +1.71 | 2.99 | +301.6% | -15.5% | 28.9 | +1.52 | 3.32 | 54.9% |
| Trend Donchian | plain | IS | 791 | 37.0% | 20% | +0.60 | 2.30 | +367.0% | -24.8% | 89.5 | +0.53 | – | – |
| Trend Donchian | plain | OOS | 232 | 28.9% | 26% | +0.07 | 1.14 | -6.8% | -17.4% | 28.8 | -0.01 | 0.12 | 40.9% |
| Trend Donchian | guard | IS | 906 | 52.8% | 37% | +0.35 | 1.92 | +185.5% | -23.4% | 102.5 | +0.30 | – | – |
| Trend Donchian | guard | OOS | 255 | 41.2% | 42% | -0.02 | 0.95 | -11.1% | -13.8% | 31.6 | -0.09 | -0.06 | 37.4% |
| Trend Donchian | 1h-bos | IS | 933 | 15.2% | 9% | +0.82 | 1.93 | +378.7% | -27.2% | 105.6 | +0.69 | – | – |
| Trend Donchian | 1h-bos | OOS | 246 | 18.7% | 17% | +0.09 | 1.10 | -7.5% | -25.2% | 30.5 | -0.09 | 0.11 | 62.9% |
| Squeeze Breakout | plain | IS | 566 | 31.4% | 19% | +0.54 | 1.94 | +312.7% | -17.0% | 75.6 | +0.47 | – | – |
| Squeeze Breakout | plain | OOS | 113 | 29.2% | 27% | +0.05 | 1.09 | -9.4% | -10.3% | 14.8 | -0.04 | 0.09 | 25.9% |
| Squeeze Breakout | 4h-cisd | IS | 444 | 18.9% | 14% | +0.41 | 1.49 | +147.3% | -25.9% | 68.3 | +0.30 | – | – |
| Squeeze Breakout | 4h-cisd | OOS | 85 | 28.2% | 24% | +0.14 | 1.21 | -15.9% | -17.3% | 11.1 | +0.02 | 0.36 | 27.9% |
| Squeeze Breakout | guard | IS | 619 | 52.2% | 43% | +0.19 | 1.42 | +136.7% | -13.5% | 82.7 | +0.14 | – | – |
| Squeeze Breakout | guard | OOS | 116 | 50.9% | 46% | +0.08 | 1.20 | -0.8% | -9.4% | 15.2 | -0.01 | 0.42 | 17.2% |
| Crash Rebound v2 | plain | IS | 388 | 64.7% | 50% | +0.23 | 1.85 | +11.1% | -19.1% | 46.6 | +0.20 | – | – |
| Crash Rebound v2 | plain | OOS | 46 | 69.6% | 47% | +0.34 | 2.55 | +6.2% | -3.6% | 6.4 | +0.30 | 1.44 | 5.1% |
| Crash Rebound v2 | guard | IS | 388 | 67.3% | 53% | +0.20 | 1.80 | +9.0% | -18.6% | 46.6 | +0.17 | – | – |
| Crash Rebound v2 | guard | OOS | 46 | 71.7% | 51% | +0.28 | 2.42 | +6.7% | -3.0% | 6.4 | +0.23 | 1.37 | 4.9% |

| Strategy | Variant | min_trades | min_profit_factor | max_drawdown_pct | min_expectancy_r | min_oos_to_is_ratio | must_survive_2x_costs | monte_carlo_dd95_max_pct | All |
|---|---|---|---|---|---|---|---|---|---|
| Trend Donchian v3 | plain | pass | pass | **fail** | pass | pass | pass | **fail** | fail |
| Trend Donchian v3 | guard | pass | pass | pass | pass | pass | pass | pass | **PASS** |
| Trend Donchian v3 | 1h-cisd | pass | pass | **fail** | pass | pass | pass | **fail** | fail |
| Trend Donchian | plain | pass | **fail** | **fail** | **fail** | **fail** | **fail** | **fail** | fail |
| Trend Donchian | guard | pass | **fail** | pass | **fail** | **fail** | **fail** | **fail** | fail |
| Trend Donchian | 1h-bos | pass | **fail** | **fail** | **fail** | **fail** | **fail** | **fail** | fail |
| Squeeze Breakout | plain | pass | **fail** | pass | **fail** | **fail** | **fail** | pass | fail |
| Squeeze Breakout | 4h-cisd | **fail** | **fail** | **fail** | **fail** | **fail** | pass | pass | fail |
| Squeeze Breakout | guard | pass | **fail** | pass | **fail** | **fail** | **fail** | pass | fail |
| Crash Rebound v2 | plain | **fail** | pass | pass | pass | pass | pass | pass | fail |
| Crash Rebound v2 | guard | **fail** | pass | pass | pass | pass | pass | pass | fail |

**Verdict per strategy:**
- **Trend Donchian v3:** plain makes money out of sample (+1.07R, PF 2.51, demo +161.5%). It fails the drawdown gate
  (-30.7%) and Monte Carlo (dd95 40.0%).
  - 1h-cisd makes more (+1.71R, PF 2.99, demo +301.6%) but its drawdowns are worse: gate -41.1%, Monte Carlo
    dd95 54.9%. It fails the same two gates.
  - **The guard version passes every gate**: 244 trades, +0.20R, PF 1.44, gate drawdown -17.1%, Monte Carlo
    dd95 27.4%, 2x costs +0.13R, OOS/IS 1.34. The demo account made only +4.8% out of sample against +161.5%
    for plain.
  - Saved as `strategies/crypto-trend-donchian-v5.yaml` (status: backtesting) with [[Crypto Trend Donchian v5]].
    Re-run from that file, it gives the same pooled numbers.
- **Trend Donchian (v1):** fails out of sample in every variant. Plain +0.07R and 1h-bos +0.09R; the guard version
  -0.02R. No version survives 2x costs.
- **Squeeze Breakout:** fails. Plain +0.05R, 4h-cisd +0.14R on 85 trades (under 100), guard +0.08R. Every
  variant fails PF, expectancy and OOS/IS.
- **Crash Rebound v2:** passes every gate except `min_trades`: 46 out-of-sample trades, +0.34R, PF 2.55. The
  guard version also gets 46 trades, at +0.28R. Too rare to judge, even pooled.

**Walk-forward by year** (the one variant that passed, Donchian v5). The rules are fixed, so each year is an
unseen fold: expectancy by entry year over all point-in-time trades, and the demo account's return that year.

| Year | Trades | Expectancy | Avg trade | Demo return |
|---|---|---|---|---|
| 2019 | 91 | -0.073R | -0.86% | -3.1% |
| 2020 | 273 | +0.343R | +3.17% | +16.9% |
| 2021 | 282 | +0.215R | +3.00% | +98.8% |
| 2023 | 243 | +0.089R | +0.36% | -14.2% |
| 2024 | 221 | +0.134R | -0.09% | +9.6% |
| 2025 | 135 | -0.087R | -1.72% | +2.7% |
| 2026 | 70 | +0.264R | +1.23% | +4.7% |

- Expectancy is positive in 5 of 7 years; the demo account lost in 2019 and 2023.
- 2018 and 2022 have no trades. BTC closed above its 200-day average on 9 days of 2018 (the average starts
  2018-03-04) and on none in 2022.
- Read it as a drawdown control, not a return engine. The win rate (55.3%) is under the 60% bar.
- It needs a forward test before anyone calls it profitable.

**Not tested here:** ICT (out by instruction). Confirm variants other than the one fixed per strategy. Squeeze on 1h
confirmation (its fixed variant was 4h). Perpetuals with real funding history: the batch's flat 0.01%/8h was charged.
Scripts: session scratch `pooled_pit.py`, `fetch_1h.py`, `pooled_md.py`; trades cached in
`data/results/research/crypto_round2/trades/`.

## Position size as the drawdown fix
Return comes first for Rassam, and the guard (v5) keeps only +4.8% out of sample. Plain v3 and v3 1h-cisd failed only
the drawdown gate and Monte Carlo, and both scale with the risk a trade. So: same pooled harness, same split, same
cached trades. Only the risk a trade changes.

**How the risk was picked:** in-sample data only, before any out-of-sample number at that risk was seen.
- The candidates were steps of 0.05% from `config/risk.yaml`'s 1% down.
- For each, the in-sample demo account was run with that risk, and Monte Carlo at that risk on the in-sample R.
- The largest risk with demo max DD ≤ 25% and dd95 ≤ 35% was frozen: **0.55%** for plain (Monte Carlo was the
  binding limit; 0.60% gave 37.2%) and **0.15%** for 1h-cisd (0.20% gave demo DD -26.2%, dd95 36.0%).
- `config/risk.yaml` was only read. The demo account got a copy with `account.risk_per_trade_pct` set. Max position
  20% and max open risk 5% stay.
- The gate's drawdown and Monte Carlo use the same risk. Expectancy, PF, win rate, 2x costs and OOS/IS do not depend
  on size.

In sample at the chosen risk:

| Version | Risk | Demo return | Demo max DD | Monte Carlo dd95 |
|---|---|---|---|---|
| v6 = v3 plain | 0.55% | +317.1% | -21.7% | 34.6% |
| v7 = v3 1h-cisd | 0.15% | +101.4% | -24.5% | 28.4% |
| v5 = v3 guard | 1.0% | +106.9% | -19.2% | 51.2% |

v5 is shown at 1%, as tested. Its in-sample dd95 at 1% is 51.2%, so the in-sample rule would have cut its risk too.

Out of sample, one look:

| Version | Risk | Trades | Win | BE win | Exp R | PF | Demo ret | Demo DD | Gate DD | MC dd95 | 2x-cost R | OOS/IS | Gates |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| v6 = v3 plain | 0.55% | 193 | 24.9% | 12% | +1.07 | 2.51 | +81.8% | -12.2% | -18.1% | 24.2% | +0.98 | 1.80 | all pass |
| v7 = v3 1h-cisd | 0.15% | 221 | 20.4% | 8% | +1.71 | 2.99 | +67.9% | -7.5% | -7.5% | 10.8% | +1.52 | 3.32 | all pass |
| v5 = v3 guard | 1.0% | 244 | 55.3% | 46% | +0.20 | 1.44 | +4.8% | -11.0% | -17.1% | 27.4% | +0.13 | 1.34 | all pass |

Demo return by year, out of sample:
- v6 = v3 plain: 2019 -0.8%, 2020 +71.9%, 2021 -1.1%, 2023 -0.8%, 2024 +3.3%, 2025 +1.7%, 2026 +3.6%
- v7 = v3 1h-cisd: 2019 -0.3%, 2020 +43.7%, 2021 -0.3%, 2023 +0.3%, 2024 -4.9%, 2025 +9.8%, 2026 +12.3%
- v5 = v3 guard: 2019 +0.2%, 2020 +0.9%, 2021 -0.7%, 2023 -0.0%, 2024 -4.1%, 2025 +3.9%, 2026 +4.7%

- **Both sized versions pass every gate.** Saved as new files, status backtesting:
  - `strategies/crypto-trend-donchian-v6.yaml`: v3 at 0.55% risk. Note [[Crypto Trend Donchian v6]].
  - `strategies/crypto-trend-donchian-v7.yaml`: v3 + 1h-cisd at 0.15% risk. Note [[Crypto Trend Donchian v7]].
  - Each file re-run from disk gives the same numbers.
- **Return out of sample:** v6 +81.8% against +161.5% for v3 at 1% (which failed) and +4.8% for v5. v6 keeps
  about half of v3's return at about half the risk.
- **v7:** the best risk-adjusted figures (demo DD -7.5%, dd95 10.8%), but less return than v6 (+67.9%) and a
  20.4% win rate. It also needs `entry.confirm` wired into the live scan before a forward test.
- **The return is lumpy.** 2020 alone gave +71.9% of v6's +81.8% and +43.7% of v7's +67.9%. In the other years each
  stayed between -4.9% and +12.3%. With the per-coin split, "out of sample" is not one recent period.
- **Live sizing does not use this.** The forward bot sizes by its own tiers (`config/screener.yaml`
  `forward_bot.risk_pct`: high 1.0%, medium 0.6%, low 0.3%, the lower of confluence and the agent's confidence;
  `forwardtest/bot.py` `risk_for`). The broker passes that to `portfolio/risk.plan`, which caps it at
  `config/risk.yaml`'s 1%. A strategy's `risk:` block is read by neither. Running v6 or v7 at their tested size live
  needs a code change in `forwardtest/` (not made here).

## Not tested
- Walk-forward and Monte Carlo: nothing passed the first gates, so they were not run.
- Other triggers or stop lengths. The four variants were fixed before the run on purpose: tuning them on these numbers
  would be fitting noise.
- `entry.confirm` is not in the live scan or paper orders.
- Perpetuals: funding would start at the signal-timeframe bar's open, slightly overstated. This run was spot only.
