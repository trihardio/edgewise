---
type: strategy
status: rejected
family: Hybrid
markets: [crypto]
timeframes: [4h]
code: strategies/crypto-ema200-cisd-short.yaml
backtests: ["[[2026-11-28 Crypto EMA200 CISD Short BINANCE-BTCUSDT 4h]]", "[[2026-11-28 Crypto EMA200 CISD Short BINANCE Binance top 40 swing]]", "[[2026-11-28 Crypto EMA200 CISD Short v2 BINANCE-BTCUSDT 4h]]", "[[2026-11-28 Crypto EMA200 CISD Short v2 BINANCE Binance top 40 swing]]", "[[2026-11-28 Crypto EMA200 CISD Short v2 BINANCE All Binance perps swing]]"]
tags: [strategy, crypto, short]
source: claude
updated: 2026-11-29
---
# Crypto EMA200 CISD Short

**Rejected on this evidence (2026-11-29):** too few trades, and the pooled out-of-sample result is flat at best. v2 is
`strategies/crypto-ema200-cisd-short-v2.yaml`.

## Edge hypothesis
Hypothesis, not a finding. Late dip-buyers and covering shorts push a bounce into the 4h EMA 200. If it is refused, the
late buyers are trapped and their selling helps the short. They keep losing because they buy a bounce inside a
downtrend. Against it: every earlier crypto short test lost or was flat after costs ([[2026-11-28 Crypto strategy lab]]),
and squeezes hit the stop.

## Concepts used
- [[CISD]], [[EMA 200 Rejection]], [[Fib 0.75 Area]], [[Golden Zone (Fibonacci)]], [[Order Block]], [[Liquidity Sweep]]

## Universe & timeframes
4h. BINANCE:BTCUSDT alone, then pooled on the Binance top 40 (swing batch, from 2018). The 40 are today's list.

## Session / time filter
None.

## HTF bias rule
No required higher-timeframe rule. BTC under its 400-bar 4h average (about 67 days) is worth one point. On BTC itself it
is BTC's own trend, not a second source.

## Setup conditions (all must be true, all computable)
Window = the last 8 bars; pivots have 8 bars on each side and are used only once confirmed.
1. An up-run of 2 or more up-close candles ends inside the window (so the CISD level is not an old one).
2. A high in the window reached within 0.25 ATR(14) of the EMA 200, or above it.
3. No close in the window was 0.5 ATR or more above the EMA 200, and the signal bar closes below it.
4. The 12 closes ending 8 bars ago were all below their EMA 200 (the rally came from below).
5. The last confirmed leg is a down-leg, the close is at most 88.6% back, and the window high retraced 68.5-88.6%
   (0.75 area) or 58-68.5% (0.618 area, weak).
6. Mean funding over 3 days is not negative. Missing funding passes.

Points: 0.75 area 2, 0.618 area 1; order block (optional), buy-side sweep, BTC trend, trigger volume (RVOL 20 above
1.2) 1 each. v1 needs 4, v2 needs 3. PROXY: the order of the touch, the up-run and the fib reach is not enforced. An order block
that broke later in the window still counts.

## Entry trigger
`cisd_bear(2)`: a 4h close below the first open of the up-run. Short at the next open.

## Stop loss
The larger of 0.5 ATR(14) above the 8-bar high, or 3.7% of the close. The distance is applied from the fill.

## Exits (targets, time stop, opposite signal)
Target 3R. Closed after 84 bars (14 days). No opposite-signal exit.

## Trade management (break-even, partials, trailing)
None. In v2, 3 of 19 out-of-sample stop-outs had first reached +1R, so break-even was not added.

## Position sizing
1% risk per trade, at most 20% of equity in one position. A stop under 5% therefore risks less than 1%.

## Filters (news, volatility regime, liquidity)
Funding as above. Nothing else.

## Parameters
| Name | Default | Range | Why |
|---|---|---|---|
| n | 8 | frozen | Sets pivot size, every window and the stop window together |
| min_run | 2 | 2-3 | A run of one candle is noise |
| min_score | v1 4, v2 3 | v1 4-5, v2 3-4 | The core rules are always required on top |
| rr | 3 | frozen | Rassam's swing aim (2R is his floor) |

`make improve` was not run: 31 out-of-sample trades cannot support tuning.

## Expected profile
Aim: 3R and winners of 10% or more. Break-even win rate before costs is 25% at a full 3R, but time-stop exits pay less.
Measured in v2 (top 40, out of sample): 38.7% wins, average win 1.71R and +9.13%, 31 trades in about 2.7 years for the
oldest coins (newer coins have a shorter window).

## Known weaknesses / failure modes
- Rare setup, squeeze risk, trades that share the same BTC moves, and a coin list biased against shorts.
- `funding(n)` turns a failed request (including a 429) into missing data, and missing data passes the filter.

## Results
| Run | Period | IS / OOS / WF | Trades | PF | Max DD | Expectancy (R) | Verdict |
|---|---|---|---|---|---|---|---|
| v1 BTC 4h | 2018-01 to 2026-11 | IS / OOS | 2 / 2 | ∞ / ∞ | OOS 1.1% | +2.93 / +1.60 | Too few trades |
| v1 top 40, job 136230e9a330 | from 2018-01 | IS / OOS | 28 / 17 | 1.78 / 0.43 | 6.9% / 7.3% | +0.42 / -0.44 | 1 of 6 gates |
| v2 BTC 4h | 2018-01 to 2026-11 | IS / OOS | 5 / 2 | 2.06 / ∞ | 2.28% / 1.1% | +0.51 / +1.60 | Too few trades |
| v2 top 40, job baa7f9741a6e | from 2018-01 | IS / OOS | 52 / 31 | 1.66 / 1.00 | 7.2% / 6.8% | +0.37 / -0.003 | 2 of 6 gates |
| v2 all perps, job a7b3d400dd8c, **incomplete: 81 of 496 coins** | from 2018-01 | IS / OOS | 77 / 47 | 1.57 / 1.06 | 6.2% / 8.5% | +0.30 / +0.04 | Do not use: Binance blocked the rest; funding may be missing |

Walk-forward and Monte Carlo were not run.

## What we learned
- BTC's 4 for 4 in v1 was luck-sized: the same rules on 40 coins lost 0.44R a trade out of sample.
- More points did not mean better trades. In v2 out of sample, the 14 score-3 trades averaged +0.52R and the 17 scoring
  4 or more averaged -0.44R. Both groups are too small to act on; do not drop the high scores to fit this.
- The extras did not show that they strengthen the setup. No single item was tested alone.
- Run large perp batches only with request throttling. The all-perps run got HTTP 429 on 95 coins, then a temporary
  Binance IP ban (HTTP 418) on 320.

## Changelog
- 2026-11-28: created
- 2026-11-29: v1 written after the edge critic's 5 required fixes: fib measured on one confirmed leg using the window
  high, a higher minimum score, BTC average shortened to fit its warm-up, a stricter sweep, and a fresh CISD run. The
  minimum stop was also separated from `rr`.
- 2026-11-29: v2 changed min_score from 4 to 3, for trade count (12 of v1's 17 out-of-sample trades scored exactly 4).
  Pooled out-of-sample was looked at 3 times: v1, v2 and the incomplete all-perps run. Both versions rejected; no v3,
  because no change had evidence behind it.
