---
type: strategy
status: backtesting
market: us
symbols: [NASDAQ:AAPL, NASDAQ:MSFT, NASDAQ:NVDA, NASDAQ:AMZN, NASDAQ:GOOGL]
timeframe: 1d
yaml: strategies/nasdaq-rsi2-uptrend-dip.yaml
tags: [strategy, mean-reversion, nasdaq]
source: claude
updated: 2026-11-25
---
# NASDAQ RSI2 Uptrend Dip

Built 2026-11-25 because Rassam asked for market-specific strategies (IDX, NASDAQ, crypto) in the Strategy Tester. Concepts: [[RSI]], [[Mean Reversion Extremes]].
Strategy Tester: grouped under US stocks. Run it from the NASDAQ stocks tab.

## Hypothesis
A sharp short dip inside a long uptrend gets bought back within days. Connors and Alvarez (2008, "Short Term Trading
Strategies That Work") found a positive edge on US stocks and indices above their 200-day average: buy a 2-period RSI
below 10, sell on a close above the 5-day average. Short-term reversal in US stocks is also documented by Lehmann (1990,
Quarterly Journal of Economics, "Fads, Martingales, and Market Efficiency"). These are the published rules, not tuned.

## Market fit
NASDAQ only. The rule trades often and only works where costs are small: no commission (a placeholder) and 2 bps of
slippage here. The same rule on IDX would pay about 1.3% a round trip, so it is a NASDAQ strategy only.

## Rules (signal on bar close, fill at next open)
- Long: close above `sma(close,200)` and `rsi(close,2) < 10`.
- Score only (does not gate): three lower closes in a row.
- Exit: first close above `sma(close,5)`, 3 ATR(14) stop, or a 10-session time stop. Long only.
- Tunable: `rsi_max` (5–15).

## Result
Strategy Tester, NASDAQ stocks tab, swing mode. Nasdaq-100 (101 rows, today's members, `config/universe/ndx100.csv`),
daily bars from 2018-01-01, long only, $10k account. Out-of-sample is the last 30% of bars. Measured 2026-11-25. Costs:
no commission (placeholder) plus 2 bps slippage. 99 stocks tested (HONA and SPCX had under 200 bars). Survivorship bias:
today's Nasdaq-100 are the winners, which flatters long strategies.

| Sample | Trades | Exp R | PF | Win % | Median stock exp R |
|---|---|---|---|---|---|
| In-sample (all stocks pooled) | 3,540 | n/a | n/a | n/a | +0.042 |
| Out-of-sample (pooled) | 1,713 | +0.02 | 1.12 | 62.5 | +0.013 |

98 stocks had out-of-sample trades. 55 of those 98 were positive.

Report: [[2026-11-24 NASDAQ RSI2 Uptrend Dip NASDAQ Nasdaq-100 swing]].

## Lesson
A large, conclusive sample with almost no edge, even with near-zero costs and a universe that favours long strategies.
The published 2008 rule looks arbitraged away. The win rate is high and the expectancy is tiny.

## Next
Do not tune it. Tuning a +0.02R rule is curve-fitting.
