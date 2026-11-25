---
type: strategy
status: backtesting
market: idx
symbols: [IDX:BBRI, IDX:BBCA, IDX:BMRI, IDX:TLKM, IDX:ASII]
timeframe: 1h
yaml: strategies/idx-intraday-gap-down-reversal.yaml
tags: [strategy, intraday, idx, gap]
source: claude
updated: 2026-11-26
---
# IDX Intraday Gap-Down Reversal

Built 2026-11-26 after Rassam asked for many new IDX intraday strategies, each on its own principle (D-072). Strategy
Tester: IDX stocks, intraday mode (hourly bars, held at most 15 sessions, out on the first profitable close from
session 5). Long only.

## Hypothesis
A gap down on no stock-specific news is mostly the overnight US move arriving at the open. The brief's model measured that the IHSG's reaction to the US night is concentrated in the opening gap. If buyers lift the stock back above its open within two hours, the gap was the low of the day.

## Market fit
Uses the one thing the IHSG direction study found: overnight news is priced at the open, not after it. A stock in an uptrend that refuses to stay down after such an open is being accumulated.

## Rules (signal on bar close, fill at next open)
- `hour('Asia/Jakarta') == 10`
- `gap_pct <= -1.5`
- `close > day_open`
- `close > ma120`
- Score only (does not gate): Volume above average, `rvol(20) > 1.2`
- Stop: `{type: expr, value: "close - day_low('Asia/Jakarta') + 0.25 * atr(14)"}`. Target: `{type: rr, value: 2.0}`. Time stop: 12 hourly bars.
- Risk: 1% of equity a trade, position capped at 20% (`config/risk.yaml`). Costs: market (buy 0.15%, sell 0.25%,
  slippage, lots of 100 shares, tick sizes).

## Why it may not work
A gap on real company news (earnings, a suspension notice, a rights issue) keeps falling; hourly bars cannot tell the two apart. Few signals: gaps of 1.5% in liquid names are rare.

## Data limits
Yahoo keeps about two years of hourly bars, so the out-of-sample part is roughly the last seven months. Yahoo's 09:00
bar for IDX stocks has no volume (see [[IDX]]), so volume ratios on the 10:00 bar are overstated.

## Result
**LQ45, hourly bars, 2024-12 to 2026-11, out of sample (last 30%), costs in: −0.12R over 20 trades, profit factor 0.75, 7 of 16 stocks positive: too few trades to judge (the gate needs 100). Not judged yet.** The out-of-sample months were a falling market (the IHSG lost 22% from its 60-session high), and the strategy is long only; a rising period is untested on hourly bars because Yahoo keeps two years.

See the newest "IDX Intraday Gap-Down Reversal IDX LQ45 intraday" note in `vault/40-Backtests/` and [[Strategy Grades]].
