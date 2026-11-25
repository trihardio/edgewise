---
type: strategy
status: rejected
market: idx
symbols: [IDX:BBRI, IDX:BBCA, IDX:BMRI, IDX:TLKM, IDX:ASII]
timeframe: 1h
yaml: strategies/idx-intraday-sweep-reclaim.yaml
tags: [strategy, intraday, idx, liquidity-sweep]
source: claude
updated: 2026-11-26
---
# IDX Intraday Prior-Day Low Sweep

Built 2026-11-26 after Rassam asked for many new IDX intraday strategies, each on its own principle (D-072). Strategy
Tester: IDX stocks, intraday mode (hourly bars, held at most 15 sessions, out on the first profitable close from
session 5). Long only.

## Hypothesis
Sell stops collect under yesterday's low. When price dips through, fills them and closes back above within the hour, the selling that was waiting there is spent and the larger uptrend can resume.

## Market fit
Reversal from a known level with a tight stop, so the loss is small when it fails. Only taken above the 20-session average: in a downtrend a break of yesterday's low usually continues.

## Rules (signal on bar close, fill at next open)
- `low < y_low`
- `close > y_low`
- `close > ma120`
- Score only (does not gate): The wick also took out a 3-bar swing low, `sweep_low(3)`
- Stop: `{type: expr, value: "close - low + 0.25 * atr(14)"}`. Target: `{type: rr, value: 2.5}`. Time stop: 18 hourly bars.
- Risk: 1% of equity a trade, position capped at 20% (`config/risk.yaml`). Costs: market (buy 0.15%, sell 0.25%,
  slippage, lots of 100 shares, tick sizes).

## Why it may not work
A tight stop means a large position; the 20% position cap in config/risk.yaml will bind. Hourly bars hide whether the reclaim happened early or in the last minute.

## Data limits
Yahoo keeps about two years of hourly bars, so the out-of-sample part is roughly the last seven months. Yahoo's 09:00
bar for IDX stocks has no volume (see [[IDX]]), so volume ratios on the 10:00 bar are overstated.

## Result
**LQ45, hourly bars, 2024-12 to 2026-11, out of sample (last 30%), costs in: −0.50R over 332 trades, profit factor 0.44, 9 of 44 stocks positive. Rejected: no edge after costs.** The out-of-sample months were a falling market (the IHSG lost 22% from its 60-session high), and the strategy is long only; a rising period is untested on hourly bars because Yahoo keeps two years.

See the newest "IDX Intraday Prior-Day Low Sweep IDX LQ45 intraday" note in `vault/40-Backtests/` and [[Strategy Grades]].
