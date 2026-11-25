---
type: strategy
status: rejected
market: idx
symbols: [IDX:BBRI, IDX:BBCA, IDX:BMRI, IDX:TLKM, IDX:ASII]
timeframe: 1h
yaml: strategies/idx-intraday-rsi2-snapback.yaml
tags: [strategy, intraday, idx, mean-reversion]
source: claude
updated: 2026-11-26
---
# IDX Intraday RSI-2 Snapback

Built 2026-11-26 after Rassam asked for many new IDX intraday strategies, each on its own principle (D-072). Strategy
Tester: IDX stocks, intraday mode (hourly bars, held at most 15 sessions, out on the first profitable close from
session 5). Long only.

## Hypothesis
Short, sharp sell-offs in a stock that is otherwise rising are mostly liquidity events: someone had to sell. Price tends to return to its short average within a few hours.

## Market fit
Mean reversion with a wide stop and a quick exit. The vault's study found RSI(14) under 30 on IDX daily bars gave +19.6 points out of sample but only +3.4 in sample, an unstable lead; this is a different, much shorter RSI on hourly bars and has to earn its own result.

## Rules (signal on bar close, fill at next open)
- `close > ma200`
- `rsi2 < 8`
- `hour('Asia/Jakarta') >= 10`
- Score only (does not gate): Two standard deviations under its 20-bar mean, `zscore(close, 20) < -2`
- Stop: `{type: atr, length: 14, mult: 2.5}`. Target: `{type: none}`. Time stop: 18 hourly bars. Early exit: `close > ma5`.
- Risk: 1% of equity a trade, position capped at 20% (`config/risk.yaml`). Costs: market (buy 0.15%, sell 0.25%,
  slippage, lots of 100 shares, tick sizes).

## Why it may not work
Many small wins and a few full-stop losses. A win of 1 to 2% leaves little after a 0.6% round trip, and Rassam's intraday minimum is 3% a winning trade.

## Data limits
Yahoo keeps about two years of hourly bars, so the out-of-sample part is roughly the last seven months. Yahoo's 09:00
bar for IDX stocks has no volume (see [[IDX]]), so volume ratios on the 10:00 bar are overstated.

## Result
**LQ45, hourly bars, 2024-12 to 2026-11, out of sample (last 30%), costs in: −0.23R over 549 trades, profit factor 0.28, 2 of 45 stocks positive. Rejected: no edge after costs.** The out-of-sample months were a falling market (the IHSG lost 22% from its 60-session high), and the strategy is long only; a rising period is untested on hourly bars because Yahoo keeps two years.

See the newest "IDX Intraday RSI-2 Snapback IDX LQ45 intraday" note in `vault/40-Backtests/` and [[Strategy Grades]].
