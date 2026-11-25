---
type: strategy
status: rejected
market: idx
symbols: [IDX:BBRI, IDX:BBCA, IDX:BMRI, IDX:TLKM, IDX:ASII]
timeframe: 1h
yaml: strategies/idx-intraday-prior-day-high-break.yaml
tags: [strategy, intraday, idx, breakout]
source: claude
updated: 2026-11-26
---
# IDX Intraday Prior-Day High Break

Built 2026-11-26 after Rassam asked for many new IDX intraday strategies, each on its own principle (D-072). Strategy
Tester: IDX stocks, intraday mode (hourly bars, held at most 15 sessions, out on the first profitable close from
session 5). Long only.

## Hypothesis
Yesterday's high is where yesterday's buyers gave up. A close above it during the session, on a move that is already directional, puts every seller of the last day at a loss and brings in breakout buyers.

## Market fit
IDX mid and large caps trend for days once they clear a prior day's range on news or foreign buying. The ADX and efficiency filters keep out the choppy days when price pokes above the high and falls back.

## Rules (signal on bar close, fill at next open)
- `crosses_above(close, y_high)`
- `hour('Asia/Jakarta') >= 10`
- `adx(14) > 20`
- `efficiency(close, 12) > 0.35`
- Score only (does not gate): Volume expansion, `rvol(20) > 1.5`
- Stop: `{type: atr, length: 14, mult: 2.0}`. Target: `{type: percent, value: 5}`. Time stop: 30 hourly bars. Early exit: `close < pdl()`.
- Risk: 1% of equity a trade, position capped at 20% (`config/risk.yaml`). Costs: market (buy 0.15%, sell 0.25%,
  slippage, lots of 100 shares, tick sizes).

## Why it may not work
The level study on the IHSG found swing highs and 60-session highs give way more often than they hold, which is the direction this trade needs, but that was the index on daily bars, not single stocks on hourly bars.

## Data limits
Yahoo keeps about two years of hourly bars, so the out-of-sample part is roughly the last seven months. Yahoo's 09:00
bar for IDX stocks has no volume (see [[IDX]]), so volume ratios on the 10:00 bar are overstated.

## Result
**LQ45, hourly bars, 2024-12 to 2026-11, out of sample (last 30%), costs in: −0.32R over 231 trades, profit factor 0.57, 12 of 44 stocks positive. Rejected: no edge after costs.** The out-of-sample months were a falling market (the IHSG lost 22% from its 60-session high), and the strategy is long only; a rising period is untested on hourly bars because Yahoo keeps two years.

See the newest "IDX Intraday Prior-Day High Break IDX LQ45 intraday" note in `vault/40-Backtests/` and [[Strategy Grades]].
