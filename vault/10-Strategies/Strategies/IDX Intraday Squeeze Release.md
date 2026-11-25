---
type: strategy
status: rejected
market: idx
symbols: [IDX:BBRI, IDX:BBCA, IDX:BMRI, IDX:TLKM, IDX:ASII]
timeframe: 1h
yaml: strategies/idx-intraday-squeeze-release.yaml
tags: [strategy, intraday, idx, volatility]
source: claude
updated: 2026-11-26
---
# IDX Intraday Squeeze Release

Built 2026-11-26 after Rassam asked for many new IDX intraday strategies, each on its own principle (D-072). Strategy
Tester: IDX stocks, intraday mode (hourly bars, held at most 15 sessions, out on the first profitable close from
session 5). Long only.

## Hypothesis
Volatility clusters: quiet stretches end in bursts. The GARCH fits in the vault put volatility persistence at 0.97 to 0.99 on every market tested. A squeeze marks the quiet; the first close outside the band marks the burst and its direction.

## Market fit
The only strategy here built on volatility state, not on a price level or an oscillator. It needs the burst to continue for a few sessions to pay 2R.

## Rules (signal on bar close, fill at next open)
- `prev(sq, 1) > 0`
- `sq < 1`
- `close > bb_up`
- `macd_hist(close) > 0`
- Score only (does not gate): Volume expansion, `rvol(20) > 1.5`
- Stop: `{type: atr, length: 14, mult: 2.0}`. Target: `{type: rr, value: 2.0}`. Time stop: 24 hourly bars.
- Risk: 1% of equity a trade, position capped at 20% (`config/risk.yaml`). Costs: market (buy 0.15%, sell 0.25%,
  slippage, lots of 100 shares, tick sizes).

## Why it may not work
The direction of the first bar out of a squeeze is often reversed (a head fake). Volatility clustering predicts the size of the next move, not its direction: the vault measured that on Bitcoin with DVOL.

## Data limits
Yahoo keeps about two years of hourly bars, so the out-of-sample part is roughly the last seven months. Yahoo's 09:00
bar for IDX stocks has no volume (see [[IDX]]), so volume ratios on the 10:00 bar are overstated.

## Result
**LQ45, hourly bars, 2024-12 to 2026-11, out of sample (last 30%), costs in: −0.23R over 198 trades, profit factor 0.68, 17 of 44 stocks positive. Rejected: no edge after costs.** The out-of-sample months were a falling market (the IHSG lost 22% from its 60-session high), and the strategy is long only; a rising period is untested on hourly bars because Yahoo keeps two years.

See the newest "IDX Intraday Squeeze Release IDX LQ45 intraday" note in `vault/40-Backtests/` and [[Strategy Grades]].
