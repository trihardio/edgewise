---
type: strategy
status: backtesting        # idea | spec | backtesting | rejected | forward-testing | live | retired
family: ICT
markets: [crypto]
timeframes: [15m]
code: strategies/ict-silver-bullet.yaml
backtests: ["[[2026-11-23 ICT Silver Bullet BINANCE-BTCUSDT 15m]]", "[[2026-11-23 ICT Silver Bullet (tuned) BINANCE-BTCUSDT 15m improve]]"]
tags: [strategy]
source: claude
updated: 2026-11-23
---
# ICT Silver Bullet

## Edge hypothesis
Inside the 10:00–11:00 New York window, liquidity is high and a sweep of a recent low is followed by a move that leaves a fair value gap; the pullback into the gap is the entry. The losers: traders stopped out by the sweep. The weak point: the window comes from US equity hours, and BTC trades 24/7.

## Concepts used
- [[Silver Bullet]] · [[Liquidity Sweep]] · [[Fair Value Gap]] · [[Market Structure Shift]] · [[Kill Zones]]

## Universe & timeframes
BINANCE:BTCUSDT, 15m, 2025-01-01 → 2026-11-23. OOS = last 30% of bars (from 2026-04-30).

## Session / time filter
`session('silver_bullet_am')` = 10:00–11:00 America/New_York (four 15m bars).

## HTF bias rule
None in the baseline.

## Setup conditions (all must be true, all computable)
1. `session('silver_bullet_am')`
2. `highest(sweep_low(3), sweep_lb) > 0`
3. `in_fvg_bull(fvg_lb)`

## Entry trigger
Next open after the three are true on a closed bar.

## Stop loss
`close - lowest(low, sweep_lb) + 0.1 * atr(14)`.

## Exits (targets, time stop, opposite signal)
`rr` target, `time_stop_bars: 16`.

## Trade management (break-even, partials, trailing)
None.

## Position sizing
0.5% risk per trade via `risk.size`.

## Filters (news, volatility regime, liquidity)
None.

## Parameters
| Name | Default | Range | Why |
|---|---|---|---|
| sweep_lb | 8 | 4–16 | bars the sweep may be ago; also stop depth |
| fvg_lb | 8 | 4–12 | bars the FVG may be ago |
| min_score | 1 | 0–2 | confluences needed |
| rr | 2 | 1.5–3 | target in R |

## Expected profile
Baseline: win rate 31% · avg win 0.70R · avg loss -0.95R · ~110 trades/year.

## Known weaknesses / failure modes
Negative before costs; the time stop decides most trades.

## Results
| Run | Period | IS / OOS / WF | Trades | PF | Max DD | Expectancy (R) | Verdict |
|---|---|---|---|---|---|---|---|
| Baseline (tuned: 16/8/2/1.5) | 2025-01 → 2026-11 | IS -0.40 / OOS -0.54 / WF 0 of 4 | 213 (OOS 58) | 0.28 OOS | -12.3% OOS | -0.54 OOS, -0.79 at 2× costs | ITERATE (engine), retire (Strategy Lab) |

## Proposed changes (2026-11-23, Strategy Lab)

Caveat: I could not run Python in this session, so stop size and long/short splits were not re-measured from the trade CSVs. Cost figures come from the task brief.

### Diagnosis
OOS win rate is 20.7% (IS 34.8%) with avg win +0.83R and avg loss -0.89R, so break-even needs about 52% and the result is -0.54R, PF 0.28; all four walk-forward folds are negative (-0.64, -0.32, -0.38, -0.57) and 100% of Monte Carlo runs end below the start. The exit mix is 110 time stops (52%), 73 stops (34%) and only 30 targets (14%) of 213 trades: the stop is the lowest low of the last 16 bars (4 hours), so the 1.5R target sits too far to be reached inside the 16-bar time stop, and avg win 0.70R means winners are mostly small time-stop exits. The search has no plateau (all top-8 IS rows are -0.38R to -0.45R), 2× costs make it -0.79R, and the brief says it is negative even before costs, so costs are not the cause. The NY-equity window is also a weak fit for a 24/7 asset, since the order flow behind it is absent on weekends.

### Change 1: trade only with the 4-day trend
Hypothesis: a sweep-and-FVG reversal against a strong trend is a pullback inside continuation and fails; with the trend it is a pullback entry. Falsified if OOS win rate stays under 30%, or OOS trades fall below 40.
```yaml
indicators:
  window: session('silver_bullet_am')
  htf: ema(close, 384)            # 384 x 15m = 4 days
long:
  rules:
    - window
    - highest(sweep_low(3), {sweep_lb}) > 0
    - in_fvg_bull(8)
    - close > htf
short:
  rules:
    - window
    - highest(sweep_high(3), {sweep_lb}) > 0
    - in_fvg_bear(8)
    - close < htf
```

### Change 2: separate the stop depth from the sweep look-back, and make the target reachable
Replaces `fvg_lb` (flat in the search; fixed at 8). Hypothesis: a stop under the last 1 to 2 hours instead of 4 hours makes 1R closer and lets targets hit before the time stop. Falsified if target exits stay below 25% of trades, or OOS expectancy is no better than -0.54R by at least 0.25R. Watch cost in R: tighter stops raise it (0.24% ÷ 0.6% = 0.40R), so the improver should report cost-R beside expectancy.
```yaml
params:
  sweep_lb: {default: 8, grid: [4, 8, 16]}
  stop_lb: {default: 8, grid: [4, 8, 16]}
  min_score: {default: 1, grid: [0, 1, 2]}
  rr: {default: 1.5, grid: [1, 1.5, 2]}
exit:
  stop: {type: expr, value: "close - lowest(low, {stop_lb}) + 0.1 * atr(14)"}
  stop_short: {type: expr, value: "highest(high, {stop_lb}) - close + 0.1 * atr(14)"}
  target: {type: rr, value: "{rr}"}
  time_stop_bars: 16
```

### Change 3: Monday–Friday only
Hypothesis: the New York 10:00 window reflects US cash-equity flow, which does not exist on Saturday and Sunday, so weekend sweeps are noise. Falsified if the weekday-only OOS expectancy is not at least 0.20R better than -0.54R, or if weekend trades were under 20% of the baseline trades (the filter then removes too little to matter). `weekday` follows pandas, Monday = 0.
```yaml
long:
  rules:
    - weekday('America/New_York') < 5
short:
  rules:
    - weekday('America/New_York') < 5
```
(Append to the rule lists in Change 1.)

### Decision
Retire. Win rate of 20.7% against a 52% break-even, 0 of 4 folds, a result that is negative before costs, and a concept tied to US equity hours all point the same way. Rassam can still run one final test with all three changes above; kill it if OOS expectancy is below 0 or fewer than 3 of 4 folds are positive. Record in the Decision Log as rejected if the final test fails.

## Changelog
- 2026-11-23: created. Baseline and tuned backtests recorded. Proposed changes added by Strategy Lab; recommendation: retire.
- 2026-11-23 · v1 tuned: OOS −0.54R, 0/4 folds. v2 final test (`strategies/ict-silver-bullet-v2.yaml`): OOS **+0.05R**, PF 1.12, only 31 trades, folds −0.38/−0.19/+0.11/−0.16 (1/4). Fails its kill rule (< 3/4 folds positive) → retire, as proposed.

## Status change (2026-11-28)
- 2026-11-28: `strategies/ict-silver-bullet.yaml` set to `status: rejected` ([[Decision Log]] D-094): pooled in-sample -0.33R a trade on the Binance top 40; vault/30-Research/2026-11-28 Crypto strategy lab.md.
- 2026-11-28: `strategies/ict-silver-bullet-v2.yaml` set to `status: rejected` ([[Decision Log]] D-094): pooled in-sample -0.30R a trade on the Binance top 40; vault/30-Research/2026-11-28 Crypto strategy lab.md.
