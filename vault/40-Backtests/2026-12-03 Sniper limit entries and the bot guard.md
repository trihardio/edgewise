---
type: backtest
date: 2026-12-03
strategies: [crypto-crash-rebound-v2, crypto-squeeze-breakout, crypto-trend-donchian-v3, crypto-trend-donchian, ict-sweep-cisd-poi-v2]
symbols: [BINANCE:BTCUSDT, BINANCE:ETHUSDT, BINANCE:SOLUSDT]
verdict: fail
decision: D-136
---
# Sniper limit entries and the bot guard (2026-12-03)

Rassam asked for smaller stops and sniper entries to raise R:R, win rate and profit on the bot's strategies, and for
the forward bot to lock in profits on running positions ([[Decision Log]] D-135, D-136).

## What was run
- **Sniper entry:** `entry.limit` (new in `backtest/engine.py`, docs/strategy-dsl.md): a limit `at` of the way from the
  signal close to its stop, live `within_bars` bars; the stop and target keep their prices. Variants 0.3×3, 0.5×3, 0.5×6.
- **Guard:** the bot's management as `exit.manage`: 33% off at +1R, break-even at +1R, SL+ to +1R at +2R. Skipped
  on Crash Rebound v2, which has its own.
- Each strategy's own timeframe and start, BTC, ETH, SOL; in-sample first 70%, out of sample last 30%
  (`service.run_backtest`, costs as configured, 2x cost stress for the gates). Script: session scratch
  `sniper_sweep.py`. Totals add the three coins; DD is the worst coin's.

| Strategy | Variant | IS trades | IS win | IS ΣR | OOS trades | OOS win | OOS ΣR | OOS worst DD |
|---|---|---|---|---|---|---|---|---|
| Crash Rebound v2 | plain | 27 | 48.1% | -1.8 | 4 | 75.0% | 3.6 | -1.8% |
| Crash Rebound v2 | limit 0.5×3 | 14 | 28.6% | -4.7 | 0 | – | 0 | 0 |
| Squeeze Breakout | plain | 37 | 45.9% | 32.9 | 12 | 41.7% | 1.9 | -2.6% |
| Squeeze Breakout | limit 0.3×3 | 24 | 20.8% | 10.3 | 8 | 12.5% | -6.1 | -2.8% |
| Squeeze Breakout | guard | 41 | 61.0% | 14.9 | 13 | 38.5% | -0.1 | -2.6% |
| Trend Donchian v3 | plain | 62 | 46.8% | 228.2 | 30 | 30.0% | 4.7 | -5.1% |
| Trend Donchian v3 | limit 0.5×3 | 46 | 28.3% | 378.9 | 28 | 10.7% | -21.4 | -9.3% |
| Trend Donchian v3 | guard | 86 | 60.5% | 112.3 | 33 | 54.5% | 2.5 | -4.6% |
| Trend Donchian | plain | 66 | 48.5% | 125.0 | 30 | 43.3% | -0.5 | -5.1% |
| Trend Donchian | limit 0.5×3 | 35 | 31.4% | 113.2 | 15 | 26.7% | 3.2 | -5.9% |
| Trend Donchian | guard | 71 | 54.9% | 79.8 | 31 | 48.4% | -0.5 | -3.5% |
| ICT Sweep CISD POI v2 | plain | 2046 | 47.1% | -398.9 | 928 | 46.3% | -224.2 | -30.7% |
| ICT Sweep CISD POI v2 | limit 0.5×3 | 1174 | 36.2% | -792.8 | 549 | 37.2% | -355.3 | -33.6% |

No run passed the `backtest_gates` (66 iterate, 12 reject). The other limit rows (0.3×3, 0.5×6, limit+guard) were
worse out of sample than plain on every strategy; the full output is in the session's `sniper.json`.

## What it shows
- **Sniper entries fail on 4 of 5 strategies.** Fewer fills (Donchian v3: 74 of 148 orders), and the win rate falls,
  in and out of sample. The one exception: Trend Donchian at 0.5×3 made +3.2R out of sample against -0.5R plain, on
  15 trades instead of 30 and a 26.7% win rate; it lost in sample (113R vs 125R), so it is noise until more data says otherwise.
  The signals that come back to the limit are mostly the ones that fail; the ones that work leave without it.
  Donchian v3's in-sample ΣR rises only because a smaller stop multiplies R; out of sample it is -21.4R.
- **Smaller stops** (the ICT v3/v4 runs, see the 2026-12-03 ICT notes) were worse too: costs are a bigger share of a smaller R.
- **The guard on trend strategies** lifts the win rate (Donchian v3 OOS 30% → 54.5%) but halves the in-sample return
  (228R → 112R) and cuts the drawdown by about a third. Smaller size would cut drawdown with less lost return. So the
  bot's guard skips trades with no target (D-136).

## The guard on the bot's own trades (replay)
The 120 closed paper trades with a stop distance, replayed on their own bars (session scratch `protect_sim.py`,
`wfmc.py`); 112 are Level limits plans.

| Rule | Total | Win | Max DD |
|---|---|---|---|
| plain | -6.1R | 35.0% | -18.8R |
| 33% at 1R, BE at 1R, SL+ 1R at 2R (live) | +0.8R | 55.0% | -11.3R |
| Level limits only, plain | -4.7R | 34.8% | -18.8R |
| Level limits only, live rule | +1.2R | 54.5% | -11.3R |

- **Walk-forward** (4 folds, best rule picked on the folds before): unseen folds -7.7R with the picked rules, -5.7R
  with the live rule, -13.6R plain. Every version lost on those folds.
- **Monte Carlo** (5,000 resamples): chance of a positive total 34% plain, 52% live rule; median max drawdown -19.3R
  plain, -12.7R live rule. The guard cuts drawdown; it does not make the plans an edge.
