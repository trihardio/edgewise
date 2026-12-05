---
type: strategy
status: rejected           # idea | spec | backtesting | rejected | forward-testing | live | retired
family: Classical
markets: [crypto]
timeframes: [4h]
code: strategies/breakout-retest-discount.yaml
backtests: ["[[2026-11-23 Breakout Retest Discount BINANCE-BTCUSDT 4h]]", "[[2026-11-23 Breakout Retest Discount (tuned) BINANCE-BTCUSDT 4h improve]]"]
tags: [strategy]
source: claude
updated: 2026-11-23
---
# Breakout Retest Discount

## Edge hypothesis
A break of structure with displacement leaves orders unfilled just beyond the broken swing. The first return to it fills them and continues the move. The losers: traders who faded the breakout, and breakout chasers who took a worse price.

## Concepts used
- [[Untested Area After Breakout]] · [[Displacement]] · [[MACD]] · [[Golden Zone (Fibonacci)]]

## Universe & timeframes
BINANCE:BTCUSDT, 4h, 2020-01-01 → 2026-11-23. OOS = last 30% of bars (from 2024-10-29).

## Session / time filter
None.

## HTF bias rule
`close > ema200` (one of four confluences; `min_score` 2 in the tuned run).

## Setup conditions (all must be true, all computable)
1. `breakout_retest_bull(n, 0.25, within)`

## Entry trigger
Next open after the retest bar closes.

## Stop loss
`close - swing_low(n) + 0.1 * atr(14)`.

## Exits (targets, time stop, opposite signal)
`rr` target, `time_stop_bars: 60`.

## Trade management (break-even, partials, trailing)
None.

## Position sizing
0.5% risk per trade via `risk.size`.

## Filters (news, volatility regime, liquidity)
None.

## Parameters
| Name | Default | Range | Why |
|---|---|---|---|
| n | 3 | 2–5 | swing size |
| within | 50 | 25–100 | bars allowed for the retest |
| min_score | 1 | 0–2 | confluences needed |
| rr | 2.5 | 2–3 | target in R |

## Expected profile
Baseline: win rate 42.6% · avg win 1.31R · avg loss -0.89R · ~20 trades/year.

## Known weaknesses / failure modes
Too few trades for the 100-trade gate; fixed-R target cuts winners; costs erase the edge at 2×.

## Results
| Run | Period | IS / OOS / WF | Trades | PF | Max DD | Expectancy (R) | Verdict |
|---|---|---|---|---|---|---|---|
| Baseline (tuned: n 5, within 25, min_score 2, rr 2) | 2020-01 → 2026-11 | IS +0.04 / OOS +0.07 / WF 2 of 4 | 136 (OOS 39) | 1.13 OOS | -4.2% OOS | +0.07 OOS, -0.01 at 2× costs | ITERATE |

## Proposed changes (2026-11-23, Strategy Lab)

Caveat: I could not run Python in this session, so stop size and long/short splits were not re-measured from the trade CSVs. Cost figures come from the task brief.

### Diagnosis
OOS expectancy is +0.07R on 39 trades, but the standard error is about 0.17R (R standard deviation about 1.07 from win rate 43.6%, avg win 1.28R, avg loss -0.87R; 1.07 ÷ √39), so +0.07R cannot be told apart from zero. Walk-forward flips sign by fold (-0.55, +0.11, -0.38, +0.24) and the folds that chose `min_score` 0 and 2 both include a positive and a negative result, so the confluence count looks like noise. Fixed targets fit poorly: 63 stops (46%), 40 time stops (29%) and only 32 targets (24%), with avg win 1.31R against a 2R target. 2× costs gives -0.01R, so costs take roughly 0.08R, and 39 OOS trades fail the 100-trade gate by a wide margin (about 18 trades a year on one symbol).

### Change 1: pool majors to reach the trade count
Hypothesis: the retest-after-displacement behaviour is generic to liquid crypto, so more symbols multiply the sample without changing the rules. Falsified if the pooled OOS expectancy is below +0.05R, or if ETH/SOL are clearly negative while BTC is positive. Note for the improver: confirm the engine pools a `symbols` list; if it runs only the first symbol, run each with `make backtest symbol=` and merge the trade lists. SOL data starts in 2020, so `start` may need to move.
```yaml
symbols: [BINANCE:BTCUSDT, BINANCE:ETHUSDT, BINANCE:SOLUSDT]
```

### Change 2: let winners run instead of a fixed 2R target
Hypothesis: a displacement breakout continues in a trend, so the payoff is skewed; a trailing exit on a trend break keeps the winners that now time out at 60 bars, while the far target (a cap) still limits outliers. Falsified if avg win does not rise above 1.31R, or expectancy falls below +0.07R.
```yaml
params:
  rr: {default: 4, grid: [3, 4, 5]}          # now a cap, not the main exit
exit:
  stop: {type: expr, value: "close - swing_low({n}) + 0.1 * atr(14)"}
  stop_short: {type: expr, value: "swing_high({n}) - close + 0.1 * atr(14)"}
  target: {type: rr, value: "{rr}"}
  exit_when: close < ema(close, 21)
  exit_short_when: close > ema(close, 21)
  time_stop_bars: 120
```

### Change 3: require a trending market, and give `n` room
Replaces `within` (25, 50 and 100 gave the same result, so fix it at 50). `n` 5 is the grid maximum in every top-8 row, so the grid moves up. Hypothesis: the retest only continues when a trend exists; ADX below the floor means range and a failed breakout. Falsified if OOS expectancy is not at least +0.07R, if the best `n` is 12 (the new edge), or if OOS trades fall below the baseline 39 per symbol.
```yaml
params:
  n: {default: 5, grid: [5, 8, 12]}
  adx_min: {default: 20, grid: [15, 20, 25]}
long:
  rules:
    - breakout_retest_bull({n}, 0.25, 50)
    - adx(14) > {adx_min}
short:
  rules:
    - breakout_retest_bear({n}, 0.25, 50)
    - adx(14) > {adx_min}
```

### Decision
Keep iterating: it is the only one of the four with positive OOS and positive IS, and OOS/IS ratio passes (1.79). The real task is sample size, so do change 1 first. Retire if pooled OOS expectancy is below +0.05R at 100 or more trades, or 2× costs stays negative.

## Changelog
- 2026-11-23: created. Baseline and tuned backtests recorded. Proposed changes added by Strategy Lab; not yet tested.
- 2026-11-23 · v1 tuned: OOS +0.07R on 39 trades (2/4 folds). v2 (`strategies/breakout-retest-discount-v2.yaml`, ADX floor + 21-EMA trailing exit, run per symbol): BTC +0.03R (42), ETH −0.09R (28), SOL +0.20R (26) OOS → pooled **+0.04R on 96 trades**. Best `n` = 12 on all three = the new grid edge, which the proposal named as falsifying. Not proven; below the 100-trade gate.

## Status change (2026-11-28)
- 2026-11-28: `strategies/breakout-retest-discount-v2.yaml` set to `status: rejected` ([[Decision Log]] D-094): pooled in-sample -0.15R a trade on the Binance top 40; vault/30-Research/2026-11-28 Crypto strategy lab.md.

## Round 2 (2026-11-28, survivorship-free)
- crypto, 4h, point-in-time top 40: clean holdout 6,217 trades, -0.18R, PF 0.76, grade F; stop-gap trades of -106R to -168R (stop can sit 0.1 ATR from the swing low). Rejection for crypto recommended to the lead. Details: [[2026-11-28 Crypto strategies round 2, survivorship-free]].
