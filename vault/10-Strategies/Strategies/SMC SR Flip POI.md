---
type: strategy
status: backtesting        # idea | spec | backtesting | rejected | forward-testing | live | retired
family: SMC
markets: [crypto]
timeframes: [1h]
code: strategies/smc-sr-flip-poi.yaml
backtests: ["[[2026-11-23 SMC SR Flip POI BINANCE-BTCUSDT 1h]]", "[[2026-11-23 SMC SR Flip POI (tuned) BINANCE-BTCUSDT 1h improve]]"]
tags: [strategy]
source: claude
updated: 2026-11-23
---
# SMC SR Flip POI

## Edge hypothesis
A level touched several times holds many resting orders. When it breaks, traders on the wrong side are trapped, and on the first retest they exit at break-even, which supplies the flow that makes the old level hold from the other side. The losers: late breakout chasers and the traders who defended the old level.

## Concepts used
- [[SR Flip]] · [[Support and Resistance]] · [[Point of Interest]] · [[CISD]] · [[RSI]]

## Universe & timeframes
BINANCE:BTCUSDT, 1h, 2022-01-01 → 2026-11-23. OOS = last 30% of bars (from 2025-06-05).

## Session / time filter
None.

## HTF bias rule
Baseline: `close > ema200` as one of four confluences (`min_score` 1).

## Setup conditions (all must be true, all computable)
1. `sr_flip_bull(10, 0.15, touches, within)`

## Entry trigger
Next open after the flip fires on a closed bar.

## Stop loss
`atr(14) × stop_atr`.

## Exits (targets, time stop, opposite signal)
`rr` target, `time_stop_bars: 72`.

## Trade management (break-even, partials, trailing)
None.

## Position sizing
0.5% risk per trade via `risk.size`.

## Filters (news, volatility regime, liquidity)
None.

## Parameters
| Name | Default | Range | Why |
|---|---|---|---|
| touches | 3 | 2–4 | level quality |
| within | 30 | 15–60 | bars allowed for the retest |
| stop_atr | 1.5 | 1–2 | stop in ATR |
| rr | 2 | 1.5–3 | target in R |

## Expected profile
Baseline: win rate 32.5% · avg win 2.16R · avg loss -1.14R · ~190 trades/year.

## Known weaknesses / failure modes
Hard stops are hit 63% of the time. Fakeouts in ranges.

## Results
| Run | Period | IS / OOS / WF | Trades | PF | Max DD | Expectancy (R) | Verdict |
|---|---|---|---|---|---|---|---|
| Baseline (tuned: touches 2, within 15, stop 2.0, rr 3) | 2022-01 → 2026-11 | IS -0.02 / OOS -0.16 / WF 1 of 4 | 910 (OOS 288) | 0.80 OOS | -27.2% OOS | -0.16 OOS, -0.30 at 2× costs | REJECT |

## Proposed changes (2026-11-23, Strategy Lab)

Caveat: I could not run Python in this session, so stop size and long/short splits were not re-measured from the trade CSVs. Cost figures come from the task brief (0.24% round trip ÷ stop %).

### Diagnosis
Break-even win rate at the tuned avg win 2.13R / avg loss 1.13R is about 34.7%; in-sample won 33.9% (-0.02R) and out-of-sample won 29.5% (-0.16R), so the loss is a 4-point win-rate drop on top of costs. 578 of 910 trades (64%) hit the stop, only 190 (21%) reach target, and avg loss is -1.14R rather than -1.0R because of fees and gap fills. `touches` 2 gives 622 IS trades at -0.02R and `touches` 3 gives 335 at -0.03R, `within` 15/30/60 is flat, and every top-8 row sits on the `stop_atr` 2.0 grid edge, so neither more trades nor tighter levels help and no plateau was found. Walk-forward is 1 of 4 positive (-0.29, +0.02, -0.03, -0.28), and Monte Carlo 95th-percentile drawdown is 39.4% against a 35% limit.

### Change 1: trend and strength as hard rules
Two of the four confluences (`close > ema200`, RSI above 50) are true about half of all bars, so `min_score` 1 filters almost nothing. Hypothesis: a flip continues the move when a trend exists; in a range the level breaks and fails, which is the 64% stop-out rate. Falsified if OOS win rate stays below 34.7% (break-even), or OOS trades fall below 100.
```yaml
params:
  adx_min: {default: 20, grid: [15, 20, 25]}      # replaces `within` (flat in the search; fixed at 30)
long:
  rules:
    - sr_flip_bull(10, 0.15, {touches}, 30)
    - close > ema200
    - adx(14) > {adx_min}
short:
  rules:
    - sr_flip_bear(10, 0.15, {touches}, 30)
    - close < ema200
    - adx(14) > {adx_min}
```

### Change 2: move the stop and target grids off the edge
Hypothesis: a wider stop cuts cost in R (0.24% on a 1.2% stop is 0.20R, on 1.8% it is 0.13R) and survives noise on a retest. Falsified if the best row lands on the new edge (`stop_atr` 4, `rr` 4) again, or if IS expectancy stays at or below -0.02R.
```yaml
params:
  touches: {default: 2, grid: [2, 3]}
  stop_atr: {default: 3.0, grid: [2.0, 3.0, 4.0]}
  rr: {default: 3, grid: [2, 3, 4]}
exit:
  stop: {type: atr, length: 14, mult: "{stop_atr}"}
  target: {type: rr, value: "{rr}"}
  time_stop_bars: 120            # the wider stop needs room; 72 bars timed out 142 trades
```

### Change 3: the retest bar must show delivery flipping
Hypothesis: a flip retest that holds shows a down-run reversed by a body close above the run's first open, which is a rejection computed from bars only. Falsified if OOS expectancy does not improve on -0.16R by 0.10R, or OOS trades fall below 100. Risk: with changes 1 and 3 together the trade count may fall below the 100-trade gate; test change 3 alone first and keep `touches` at 2.
```yaml
long:
  rules:
    - sr_flip_bull(10, 0.15, {touches}, 30)
    - close > ema200
    - adx(14) > {adx_min}
    - highest(cisd_bull(2), 3) > 0
  confluences:
    min_score: 1
    items:
      - {name: Inside a POI, when: "poi_bull(3)", weight: 1}
      - {name: RSI above 50, when: "rsi(close, 14) > 50", weight: 1}
short:
  rules:
    - sr_flip_bear(10, 0.15, {touches}, 30)
    - close < ema200
    - adx(14) > {adx_min}
    - highest(cisd_bear(2), 3) > 0
  confluences:
    min_score: 1
    items:
      - {name: Inside a POI, when: "poi_bear(3)", weight: 1}
      - {name: RSI below 50, when: "rsi(close, 14) < 50", weight: 1}
```

### Decision
Iterate once. IS is the closest of the four to break-even (-0.02R, plateau -0.05R) and one fold was positive, but OOS and fold 4 (-0.28R) say it is not yet an edge. Retire if OOS expectancy is below +0.05R, OOS trades are below 100, or fewer than 3 of 4 folds are positive.

## Changelog
- 2026-11-23: created. Baseline and tuned backtests recorded. Proposed changes added by Strategy Lab; not yet tested.
- 2026-11-23 · v1 tuned: OOS −0.16R (288 trades), 1/4 folds, MC dd95 39.4%. v2 (`strategies/smc-sr-flip-poi-v2.yaml`): OOS **−0.06R**, PF 0.90, 51 trades, folds −0.06/−0.14/+0.29/−0.32 (1/4), MC dd95 10.2%. Fails its kill rule (OOS < +0.05R, < 100 trades, < 3/4 folds).

## Status change (2026-11-28)
- 2026-11-28: `strategies/smc-sr-flip-poi.yaml` set to `status: rejected` ([[Decision Log]] D-094): BTC out of sample -0.18R over 288 trades (grade F); vault/30-Research/2026-11-28 Crypto strategy lab.md.
- 2026-11-28: `strategies/smc-sr-flip-poi-v2.yaml` set to `status: rejected` ([[Decision Log]] D-094): pooled in-sample -0.06R a trade on the Binance top 40; vault/30-Research/2026-11-28 Crypto strategy lab.md.
