---
type: strategy
status: backtesting
market: idx
symbols: [IDX:BBCA, IDX:BBRI, IDX:BMRI, IDX:TLKM, IDX:ASII]
timeframe: 1d
yaml: strategies/idx-calm-uptrend.yaml
tags: [strategy, trend, idx]
source: claude
updated: 2026-11-25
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
