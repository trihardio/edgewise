---
type: strategy
status: rejected
market: idx
symbols: [IDX:BBRI, IDX:BBCA, IDX:BMRI, IDX:TLKM, IDX:ASII]
timeframe: 1h
yaml: strategies/idx-intraday-opening-range-break.yaml
tags: [strategy, intraday, idx, opening-range]
source: claude
updated: 2026-11-26
---
# IDX Intraday Opening Range Break

Built 2026-11-26 after Rassam asked for many new IDX intraday strategies, each on its own principle (D-072). Strategy
Tester: IDX stocks, intraday mode (hourly bars, held at most 15 sessions, out on the first profitable close from
session 5). Long only.

## Hypothesis
The first hour sets a range while overnight orders clear. A close above that range later in the morning means buyers absorbed the opening supply and still want more. The stop is the day's low: if price returns there, the break was false.

## Market fit
The vault measured that the day's high falls in the first hour on 64% of IDX stock-days, so most opening-range breaks should fail. This strategy tests the minority: breaks that come with volume in a stock already trending up. Expect a low win rate; it lives or dies on the 2R target.

## Rules (signal on bar close, fill at next open)
- `hour('Asia/Jakarta') >= 10`
- `hour('Asia/Jakarta') <= 11`
- `close > or_high`
- `close > ema35`
- `rvol(20) > 1.2`
- Score only (does not gate): Trend has strength (ADX above 20), `adx(14) > 20`
- Stop: `{type: expr, value: "max(close - day_low('Asia/Jakarta'), atr(14))"}`. Target: `{type: rr, value: 2.0}`. Time stop: 12 hourly bars.
- Risk: 1% of equity a trade, position capped at 20% (`config/risk.yaml`). Costs: market (buy 0.15%, sell 0.25%,
  slippage, lots of 100 shares, tick sizes).

## Why it may not work
Works against a measured tendency (the first hour usually holds the day's high). A 0.6% round trip eats a third of a 2% win.

## Data limits
Yahoo keeps about two years of hourly bars, so the out-of-sample part is roughly the last seven months. Yahoo's 09:00
bar for IDX stocks has no volume (see [[IDX]]), so volume ratios on the 10:00 bar are overstated.

## Result
**LQ45, hourly bars, 2024-12 to 2026-11, out of sample (last 30%), costs in: −0.22R over 416 trades, profit factor 0.57, 10 of 44 stocks positive. Rejected: no edge after costs.** The out-of-sample months were a falling market (the IHSG lost 22% from its 60-session high), and the strategy is long only; a rising period is untested on hourly bars because Yahoo keeps two years.

See the newest "IDX Intraday Opening Range Break IDX LQ45 intraday" note in `vault/40-Backtests/` and [[Strategy Grades]].
