---
type: strategy
status: backtesting
market: idx
symbols: [IDX:BBCA, IDX:BBRI, IDX:BMRI, IDX:TLKM, IDX:ASII]
timeframe: 1d
yaml: strategies/idx-calm-uptrend-v2.yaml
tags: [strategy, trend, idx]
source: claude
updated: 2026-11-26
---
# IDX Calm Uptrend

Built 2026-11-25 because Rassam asked for market-specific strategies (IDX, NASDAQ, crypto) in the Strategy Tester. Concepts: [[Volatility Estimators]], [[Quant]].
Strategy Tester: grouped under IDX stocks. Run it from the IDX stocks tab.

## Hypothesis
A large-cap IDX stock in a steady uptrend keeps rising for weeks. The best entry is a pullback to the 20-day average
when volatility is low. The vault measured two "avoid" signals on IDX: high ATR and price far above the 20-day average
did worse ([[2026-11-24 IDX Brief day-by-day]]). This rule avoids both. It holds until the trend breaks, so it trades
rarely and pays the IDX round-trip cost less often.

## Market fit
IDX only. The vault measured a real round trip at about 1.3% (fees 0.4% plus one 0.44% tick each way), so any rule that
turns over fast loses to cost. Five to forty session swing ideas (breakouts, pullbacks, momentum) all lost after fees. A
long hold with few trades is the only shape that has a chance here. A US rule with the same logic would not need this
filter, because US costs are close to zero.

## Rules (signal on bar close, fill at next open)
- Long: `ma50 > ma200` and close above `ma50` (uptrend), close crosses above `sma(close,20)`, `pct_rank(atr_pct,250) < 50`
  (ATR in the calmer half of its past year), and close no more than 3% above the 20-day average.
- Score only (does not gate): CMF 20 above 0.
- Exit: close below the 50-day average, 3 ATR(14) stop, or a 60-session time stop. Long only.
- Tunable: `atr_rank_max` (40–60), `stretch_max` (2–4%).

## Result
Strategy Tester, IDX stocks tab, swing mode. LQ45 (45 stocks, today's members), daily bars from 2018-01-01, long only.
Out-of-sample is the last 30% of bars. Measured 2026-11-25. Costs: buy 0.15%, sell 0.25%, plus 10 bps slippage. Tick size
is not modelled, so these results lean optimistic.

| Sample | Trades | Exp R | PF | Win % | Median stock exp R |
|---|---|---|---|---|---|
| In-sample (all stocks pooled) | 363 | n/a | n/a | n/a | -0.114 |
| Out-of-sample (pooled) | 101 | +0.07 | 1.19 | 17.8 | -0.215 |

45 stocks tested. 30 had out-of-sample trades. 12 of those 30 were positive. Gates: 0.15R and PF 1.3.

Report: [[2026-11-24 IDX Calm Uptrend IDX LQ45 swing]].

## Lesson
No edge. The pooled out-of-sample result is positive but below both gates. The median stock loses, so a few big winners
carry the pool. With the real tick cost in, the result is likely negative. A win rate of 17.8% means the rule needs big
winners to pay for many small losses.

## Next
Rerun after tick size is modelled. Do not tune `atr_rank_max` or `stretch_max` on a pool that is below the gates.

## v2 (2026-11-26): at least 3 of 6 strength checks, kept beside v1 (D-075)
- 2026-11-26 · v2 · one change: five checks join the CMF one and at least 3 of the 6 must hold (`min_score` 0 → 3).
  Rules and exits are v1's. Asked by Rassam: drop trades with only 1-2 confluences matched and lift the grade.
- Picked in-sample only (1,403 trades of batch `1db5ebd8c189`, rebuilt with entry-bar features): 20%+ above the 200-day
  +0.42R vs +0.03R; 120-day gain over 30% +0.41R vs +0.03R; 200-day up 3.5% in 20 sessions +0.37R vs +0.05R; Bollinger
  width off its lowest quarter +0.33R vs +0.06R; up 1.6%+ on the day +0.24R vs -0.02R; CMF above 0 +0.26R vs +0.08R.
- v1 was archived, then restored the same day: Rassam's main concern is the return, and v1's pooled return is higher.
  v1 stays the main file; v2 (`strategies/idx-calm-uptrend-v2.yaml`) is the lower-drawdown variant. Method and the other strategies: [[2026-11-26 IDX strategy refit, confluence floor]].

| Version | Job | OOS trades | Win % | Exp R (OOS / IS) | PF | Pooled DD | Pooled return | MC median | Demo account | 2x costs R | Gates | Grade |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| v1 | `1db5ebd8c189` | 714 | 19.3 | 0.128 / 0.161 | 1.37 | 29.7% | +116.9% | +110.8% | +21.4% | 0.079 | 4/6 | D |
| v2 | `45f6ed64038e` | 291 | 19.2 | 0.170 / 0.374 | 1.48 | 22.0% | +52.2% | +49.9% | +39.0% | 0.255 | 5/6 | C |

All IDX (838 stocks), swing, 1d, from 2018-01-01, junk filter on, OOS = last 30% of each stock.

What we learned (v2):
- Better per trade and shallower, not more often right: expectancy and drawdown improved, the win rate stayed at 19%.
- The pooled return and the Monte Carlo median fell by more than half because 423 small-winner trades are gone. On one
  account with the risk limits the return rose, since v1 could never hold all its trades at once.
- v2 fails OOS/IS (0.45): its in-sample figure is inflated by the selection. It is a candidate chosen after two
  out-of-sample looks (this set, and the shared 5-check set at +0.27R on 175 trades in a filter estimate).
- Still one year: 2025 +0.51R, 2024 +0.08R, 2026 -0.22R. 23% of stocks positive, median stock -0.30R: capped at C.
- Do not trade it yet. Next: a forward test; tick size is not modelled.

**2026-11-26, later (D-076):** Rassam made the rule exact: the gain that must not fall is the demo account's (one
Rp 100 M account under `config/risk.yaml`). On that account v2 made +39.0% against v1's +21.4% with the same 8.6%
drawdown, so v2 is the main file again and v1 is back in the Tester archive.

## v3 (2026-11-27): only stocks up more than 26.9% over a year (D-084)
v3 = v2 plus ONE rule, `roc(close, 252) > 26.9` (in-sample tercile cut; [[2026-11-27 Quant anomalies on IDX]]). Real
All IDX batch `8c423e15d574`, junk filter on: 213 out-of-sample trades at +0.32R (v2: 291 at +0.17R), all six gates
pass (v2: 5 of 6), demo account +54.6% with a 6.5% drawdown (v2: +39.0%, 8.6%). Grade C, score 70.3 (v2 49.2), capped
by the share of winning stocks (38 of 140). v2 is archived in the Tester (restorable). The filter was picked after an
out-of-sample look, so this run is a further look; a forward test decides.

