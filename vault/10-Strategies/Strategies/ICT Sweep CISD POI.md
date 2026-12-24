---
type: strategy
status: retired        # idea | spec | backtesting | rejected | forward-testing | live | retired
family: ICT
markets: [crypto]
timeframes: [1h]
code: strategies/ict-sweep-cisd-poi.yaml
backtests: ["[[2026-11-23 ICT Sweep CISD POI BINANCE-BTCUSDT 1h]]", "[[2026-11-23 ICT Sweep CISD POI (tuned) BINANCE-BTCUSDT 1h improve]]"]
tags: [strategy]
source: claude
updated: 2026-11-23
---
# ICT Sweep CISD POI

**Retired on 2026-12-04 (D-150), numbers added on 2026-12-25 (round 22, D-247):** v2: 2026-12-04 (D-150): grade F; crypto round 6 (57,800 ICT versions) found no version that beats random entries. 2026-12-25 (round 22), do not trade: loses money in every year since 2022, 13.9% a year after costs (14,257 trades, 47% win, -0.17R); v3: 2026-12-04 (D-150): grade F; crypto round 6 (57,800 ICT versions) found no version that beats random entries. 2026-12-25 (round 22), do not trade: loses money in every year since 2022, 20.0% a year after costs (16,240 trades, 28% win, -0.27R); v4: 2026-12-04 (D-150): grade F; crypto round 6 (57,800 ICT versions) found no version that beats random entries. 2026-12-25 (round 22), do not trade: loses money in every year since 2022, 24.6% a year after costs (18,590 trades, 44% win, -0.29R); v5: 2026-12-04 (D-150): grade F; crypto round 6 (57,800 ICT versions) found no version that beats random entries. 2026-12-25 (round 22), do not trade: loses money in every year since 2022, 4.3% a year after costs (2,478 trades, 44% win, -0.29R)

## Edge hypothesis
Stops resting under a recent swing low are a pool of forced sell orders. Once that pool is taken (sweep) and delivery flips ([[CISD]]), the buyers who sold into the sweep are trapped, and price returns to the zone ([[Point of Interest]]) that started the move. The losers: breakout sellers and stop-outs who entered the sweep.

## Concepts used
- [[CISD]] · [[Point of Interest]] · [[Golden Zone (Fibonacci)]] · [[Liquidity Sweep]] · [[Kill Zones]]

## Universe & timeframes
BINANCE:BTCUSDT, 1h, 2022-01-01 → 2026-11-23. OOS = last 30% of bars (from 2025-06-05).

## Session / time filter
None as a rule. London/NY AM is one confluence.

## HTF bias rule
Baseline: `close > ema200` as one confluence of four.

## Setup conditions (all must be true, all computable)
1. `highest(sweep_low(3), sweep_lb) > 0`
2. `highest(cisd_bull(2), cisd_lb) > 0`
3. `poi_bull(3)`

## Entry trigger
Next open after all three are true on a closed bar.

## Stop loss
`close - lowest(low, sweep_lb) + 0.1 * atr(14)` (beyond the swept low).

## Exits (targets, time stop, opposite signal)
`rr` target, `time_stop_bars: 48`.

## Trade management (break-even, partials, trailing)
None.

## Position sizing
0.5% risk per trade via `risk.size`.

## Filters (news, volatility regime, liquidity)
None.

## Parameters
| Name | Default | Range | Why |
|---|---|---|---|
| sweep_lb | 12 | 6–24 | bars the sweep may be ago; also stop depth |
| cisd_lb | 6 | 3–12 | bars the CISD may be ago |
| min_score | 1 | 0–2 | confluences needed |
| rr | 2.5 | 1.5–3.5 | target in R |

## Expected profile
Baseline: win rate 42% · avg win 1.00R · avg loss -0.95R · ~175 trades/year.

## Known weaknesses / failure modes
Costs. No look-ahead problem is known; the test suite covers all functions.

## Results
| Run | Period | IS / OOS / WF | Trades | PF | Max DD | Expectancy (R) | Verdict |
|---|---|---|---|---|---|---|---|
| Baseline (tuned: 24/3/1/1.5) | 2022-01 → 2026-11 | IS -0.12 / OOS -0.15 / WF 0 of 4 | 860 (OOS 277) | 0.74 OOS | -20.8% OOS | -0.15 OOS, -0.28 at 2× costs | REJECT |

## Proposed changes (2026-11-23, Strategy Lab)

Caveat: I could not run Python in this session, so I did not re-measure stop sizes or long/short splits from the trade CSVs. The 0.9–2% stop figure and the 0.12–0.27R cost figure come from the task brief. Check: 0.24% round trip (0.1% + 0.1% + 2 bps + 2 bps) ÷ 0.9% = 0.27R, ÷ 2% = 0.12R. That arithmetic is consistent.

### Diagnosis
Win rate is 42% with avg win +1.00R against avg loss -0.95R, so expectancy is -0.13R (-0.15R OOS), and no walk-forward fold is positive (-0.29, -0.18, -0.25, -0.09). Only 234 of 860 trades (27%) reach the 1.5R target while 255 (30%) time out and 370 (43%) stop out, so avg win 1.00R is well below the 1.5R target. `min_score` 0 and 1 give IS -0.11 and -0.12R, so the confluences filter nothing, and every top-8 search row sits on a grid edge (`sweep_lb` 24 = max, `cisd_lb` 3 = min), so no plateau was found. Costs of 0.12–0.27R per trade turn a roughly flat gross result into -0.13R and -0.28R at 2× costs.

### Change 1: move the grids off their edges
Hypothesis: a deeper swept low means a wider stop, which cuts cost in R, and a faster CISD means less late entry. Falsified if the best row lands on the new edge again, or OOS expectancy is no better than -0.15R.
```yaml
params:
  sweep_lb: {default: 48, grid: [24, 48, 72]}
  cisd_lb: {default: 2, grid: [1, 2, 3]}
```

### Change 2: trend alignment becomes a hard rule
Hypothesis: sweeps of a pullback low in an uptrend trap counter-trend sellers; sweeps against the trend are the start of continuation, not reversal. Falsified if OOS expectancy does not beat -0.15R by at least 0.10R, or OOS trades fall below 100.
```yaml
indicators:
  ema200: ema(close, 200)
  trend_up: ema200 > prev(ema200, 24)
  trend_dn: ema200 < prev(ema200, 24)
long:
  rules:
    - swept_l > 0
    - cisd_l > 0
    - poi_bull(3)
    - close > ema200
    - trend_up
  confluences:
    min_score: 1
    items:
      - {name: In discount, when: "discount(50)", weight: 1}
      - {name: Retraced 50%+ of the leg, when: "fib_retrace(5) >= 0.5", weight: 1}
      - {name: London or NY AM kill zone, when: "session('london') or session('ny_am')", weight: 1}
short:
  rules:
    - swept_h > 0
    - cisd_h > 0
    - poi_bear(3)
    - close < ema200
    - trend_dn
  confluences:
    min_score: 1
    items:
      - {name: In premium, when: "premium(50)", weight: 1}
      - {name: Retraced 50%+ of the leg, when: "fib_retrace(5, 'down') >= 0.5", weight: 1}
      - {name: London or NY AM kill zone, when: "session('london') or session('ny_am')", weight: 1}
```

### Change 3: skip trades whose stop is too small for the fee
Replaces the `min_score` param, which was worth 0.01R. A 0.24% round trip on a 1.0% stop costs at most 0.24R. Hypothesis: small-stop trades pay a fixed fee for the same gross edge, so removing them raises net R. Falsified if OOS expectancy improves by less than 0.05R, or if the 2× cost gap (-0.28 vs -0.15) does not shrink.
```yaml
params:
  min_stop_pct: {default: 1.0, grid: [0.6, 1.0, 1.5]}   # replaces min_score
long:
  rules:
    - "(close - lowest(low, {sweep_lb})) > 0.01 * {min_stop_pct} * close"
short:
  rules:
    - "(highest(high, {sweep_lb}) - close) > 0.01 * {min_stop_pct} * close"
```
(Append to the rule lists in Change 2. Stop distance in the filter omits the 0.1×ATR pad, which makes the filter slightly looser than the real stop.)

### Decision
Iterate once, then stop. Test the changes one at a time first (ablation), then combined. Retire if OOS expectancy is below +0.05R, fewer than 3 of 4 folds are positive, or OOS trades fall below 100. Baseline Monte Carlo shows 99.2% of runs end below the start; that has to flip.

## Changelog
- 2026-11-23: created. Baseline and tuned backtests recorded. Proposed changes added by Strategy Lab; not yet tested.
- 2026-11-23 · v1 tuned: OOS −0.15R (277 trades), 0/4 folds positive. v2 (`strategies/ict-sweep-cisd-poi-v2.yaml`, all 3 proposals) tuned: OOS **+0.02R**, PF 1.07, 106 trades, folds +0.02/−0.03/−0.09/+0.34 (2/4), MC dd95 7.7%. Best `sweep_lb` 72 and `min_stop_pct` 1.5 sit on grid edges (no plateau). Fails its pre-set kill rule (OOS < +0.05R, < 3/4 folds).

## Status change (2026-11-28)
- 2026-11-28: `strategies/ict-sweep-cisd-poi.yaml` set to `status: rejected` ([[Decision Log]] D-094): pooled in-sample -0.20R a trade on the Binance top 40; vault/30-Research/2026-11-28 Crypto strategy lab.md.
- 2026-11-28: `strategies/ict-sweep-cisd-poi-v2.yaml` set to `status: rejected` ([[Decision Log]] D-094): pooled in-sample -0.09R a trade on the Binance top 40; vault/30-Research/2026-11-28 Crypto strategy lab.md.

## Round 6 (2026-12-04, [[2026-12-04 Crypto strategies round 6, brute force]])
About 57,800 versions (1h and 4h, BTC/ETH/SOL and the point-in-time top 10, long and short): no finalist. v2-v5 lose on training and validation (-0.02R to -0.33R). The only profit, 4h longs while BTC is strong, matched random entries under the same filter. D-150.

## Concepts used (linked 2026-12-05)
From the rules' DSL calls, joined to the concept library (`config/concepts.yaml`, `python -m lemma concepts`).
- `strategies/ict-sweep-cisd-poi-v2.yaml`: [[Fibonacci Retracement]] · [[Time-Series Momentum]]
  - Flag: Liquidity sweep is measured as failing in this market: "every sweep strategy so far graded D or F" ([[Liquidity Sweep]])
  - Flag: Fibonacci retracement is measured as failing in this market: "pullbacks do not stop at Fibonacci levels more often than at nearby ratios" ([[Fibonacci Retracement]])
- `strategies/ict-sweep-cisd-poi-v3.yaml`: [[Fibonacci Retracement]] · [[Time-Series Momentum]]
  - Flag: Liquidity sweep is measured as failing in this market: "every sweep strategy so far graded D or F" ([[Liquidity Sweep]])
  - Flag: Fibonacci retracement is measured as failing in this market: "pullbacks do not stop at Fibonacci levels more often than at nearby ratios" ([[Fibonacci Retracement]])
- `strategies/ict-sweep-cisd-poi-v4.yaml`: [[Fibonacci Retracement]] · [[Time-Series Momentum]]
  - Flag: Liquidity sweep is measured as failing in this market: "every sweep strategy so far graded D or F" ([[Liquidity Sweep]])
  - Flag: Fibonacci retracement is measured as failing in this market: "pullbacks do not stop at Fibonacci levels more often than at nearby ratios" ([[Fibonacci Retracement]])
- `strategies/ict-sweep-cisd-poi-v5.yaml`: [[Fibonacci Retracement]] · [[Time-Series Momentum]]
  - Flag: Liquidity sweep is measured as failing in this market: "every sweep strategy so far graded D or F" ([[Liquidity Sweep]])
  - Flag: Fibonacci retracement is measured as failing in this market: "pullbacks do not stop at Fibonacci levels more often than at nearby ratios" ([[Fibonacci Retracement]])
