---
type: concept
status: draft
family: Quant
aliases: ['Breadth', 'Percent above moving average']
detector: edgewise.data.breadth:for_bars (DSL `breadth(n)`)
tags: [concept, quant, idx, regime]
source: claude
updated: 2026-11-26
---
# Market Breadth

## Definition
The share of a market's stocks that closed above their own N-day average. `breadth(50) = 0.62` means 62% of IDX
stocks are above their 50-day average. It measures how many stocks take part in a move, which an index cannot show:
IHSG is carried by a few large caps.

## Why it matters on IDX
IDX is long-only for a retail account, so a strategy cannot earn from a falling market: it can only stand aside. The
measurement below says the market's participation decides whether a long entry pays, more than the entry pattern does.

## Measured (2026-11-26, All IDX 838 stocks, junk filter on, net of a 0.6% round trip)
Mean net return 20 sessions after a next-open entry, daily bars. In-sample = first 70% of each stock's bars
(2018 to mid-2024), out-of-sample = the rest.

| Entry signal | In-sample, breadth(50) > 50% | In-sample, < 35% | Out-of-sample, > 50% | Out-of-sample, < 40% |
|---|---|---|---|---|
| New 60-day closing high | +5.3% | -0.1% | +4.5% | -2.3% |
| New 20-day closing high | +5.6% | -0.3% | +4.2% | -2.6% |
| New 250-day high after a base | +7.5% | -1.0% | +5.1% | -4.8% |
| Break of structure (5-bar swings) | +4.5% | -1.0% | +2.3% | -3.1% |
| Bullish FVG retest | +3.6% | -1.1% | +1.8% | -3.4% |
| Order-block retest | +2.9% | -0.1% | +1.5% | -4.1% |
| Close back above the 20-day average | +2.6% | -0.5% | +0.5% | -6.3% |
| RSI(2) dip in an uptrend | +1.1% | +1.0% | +2.0% | -3.2% |

Strong stocks (120-day gain over 30%, fast-rising 200-day average) gain the most when breadth is high and lose the
most when it is low (out-of-sample, breadth under 40%: -4% to -18% in 20 sessions). Full tables:
[[2026-11-26 Why known setups fail on IDX]].

## Codified rule
- Market filter: `breadth(50) > 0.5` (stricter) or `> 0.4` (looser). The band between 40% and 50% is mixed.
- Timing: a daily bar reads its own session; an intraday bar reads the session before. See `docs/strategy-dsl.md`.
- History: above 50% on 18% of sessions 2018 to mid-2024, 61% of 2025, 31% of 2026. On 2026-11-25 it read 15%.

## Two more readings (round 3, 2026-11-26)
- **Short-term breadth can be too high.** On hourly entries, `breadth(20) > 0.65` marks a late rally: pooled in-sample
  −0.11R against +0.19R below it, worse in 7 of 7 hourly strategies, also with April 2026 left out. All seven hourly
  strategies now require `breadth(20) < 0.65`. On daily trend entries a short dip in breadth inside a broad market
  (20-day reading under the 50-day one) did better than a rising one.
- **Long-term breadth, `breadth(200) > 0.5`,** separates winners in-sample on the daily trend family (52-Week v6:
  +0.62R against +0.12R). As a real run it kept the per-trade gain on the 52-Week family, lowered the demo return
  (fewer trades) and failed on Calm Uptrend, so no strategy uses it as a rule.

## Limits
- The universe is today's listing, so delisted stocks are missing and old readings lean slightly high.
- The table is a local cache (`make breadth`). A stale table reads NaN and blocks entries; it never guesses.
- A filter that keeps a strategy out of a falling market leaves few trades in a falling test window. The grade then
  reads thin (D) or F for lack of trades, which says the window was bad, not that the filter is wrong.
- Thresholds 40% and 50% are round numbers from the in-sample split, checked once out of sample. Not tuned further.

## Related
[[Cross-Sectional Momentum]] · [[Market Theories]] · [[Quant]]

## Connections (2026-11-27)
- **Still the only filter that holds:** [[2026-11-27 Time-series tests on IDX]] tested ratio, memory and volatility features as extra gates and found none that kept both the order and the total R out of sample. The breadth reference row did (low tercile -0.05R out of sample, total R kept +2%). That is IDX only.
- **Little overlap with the new features:** in-sample correlation between breadth and the VR, Hurst, Ljung-Box and lag-1 features was only 0.09 to 0.13 ([[2026-11-27 Time-series tests on IDX]]). They are not a substitute for breadth.
- **A hand-made regime:** breadth(50) above 0.5 is a two-state label. See [[Regime Switching Models]]. It is also a market-trend measure, close in spirit to [[Time-Series Momentum]] (hypothesis).
- **Overlap and trials:** 20-session forward windows overlap, so means are autocorrelated ([[Autocorrelation and Ljung-Box]]). Thresholds were checked once out of sample, as the note says. See [[Deflated Sharpe Ratio and Backtest Overfitting]].
- **Use:** vetoes long entries on IDX when breadth(50) is low. Measured (this note). Do not port the thresholds to US or crypto without a new test.
