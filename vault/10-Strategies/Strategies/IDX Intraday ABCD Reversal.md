---
type: strategy
status: backtesting
market: idx
symbols: [IDX:BBRI, IDX:BBCA, IDX:TLKM, IDX:ASII, IDX:ADRO]
timeframe: 1h
yaml: strategies/idx-intraday-abcd-reversal-v3.yaml
tags: [strategy, intraday, idx, harmonic, abcd]
source: claude
updated: 2026-12-11
---
# IDX Intraday ABCD Reversal

Built 2026-11-25 for Rassam to refine (he asked for strategies from Elliott waves, AB=CD and the other learned concepts, with targets of at least 3-5% a trade intraday and 10-15% swing). Concepts: [[Harmonic Patterns]], [[Fibonacci Retracement]], [[VWAP]].
Strategy Tester: grouped under IDX stocks, intraday mode. Long only, hourly bars, target +5%.

## Hypothesis
On hourly bars, an A-B-C correction that reaches the AB=CD zone should end and turn up. Wait until after the first hour of
the day. The vault measured the day's high in the first hour on 64% of IDX stock-days, so buying early buys near the
top on average. Trade only stocks that move at least 1% an hour, because a 4% target needs movement.

## Market fit
IDX stocks on the hourly chart. Yahoo keeps about 2 years of hourly bars, so the test starts 2025-01-01. Long only
because IDX retail cannot short. A 4% target against a 1.3% round trip leaves about 2.7%, under Rassam's 3% floor, so the
cost is the main risk here. The tester's intraday mode caps the hold at 3 trading days (21 hourly bars).

## Rules (signal on bar close, fill at next open)
- After the first hour: `hour('Asia/Jakarta') >= 10`. The 09:00 bar never signals.
- Zone: `abcd('bull', 3)`. The bar trades into the AB=CD zone of the last three confirmed 3-bar swings. C has retraced
  0.382 to 0.886 of AB, and D sits at 1.0 to 1.272 times AB beyond C.
- Turn up: `close > open`.
- Movement: `atr(14) / close * 100 >= 1.0` (hourly ATR at least 1% of price).
- Score only (does not gate, `min_score: 0`): close above the day's VWAP, `close > avwap('D')`.
- Stop: -2.5%. Target: +5%. Time stop: 21 hourly bars. Long only.
- Risk: 1% of equity per trade, position capped at 20% (`config/risk.yaml`).
- Costs: market (fees, slippage, IDX lot of 100 shares).
- Swings are confirmed pivots, so no lookahead. A 3-bar swing is known 3 bars after it forms.

## Evidence
- Day's high in the first hour on 64% of IDX stock-days, the low on 54%. Buying the open buys the top of the day on
  average. From [[2026-11-24 IDX Brief day-by-day]] (hourly bars, in-sample).
- AB=CD has no independent test the vault could find ([[Harmonic Patterns]]). The D-042 measure covered the nine XABCD
  patterns on daily bars, found a gap that was gone after 2025-05-31, and ended with "not a signal".
- [[Fibonacci Retracement]] on BTC 4h: pullbacks do not stop at Fibonacci levels more often than at nearby ratios.
- No test of AB=CD on IDX hourly bars exists in the vault. The timing filter (after the first hour) and the 1% ATR floor
  are reasoned from the first-hour fact, not measured.

## Status
Not backtested yet. Run it in the Strategy Tester: IDX stocks tab, All IDX, Intraday.

## Ideas to refine
Change one thing at a time.
- Target: set to +5% on 2026-11-25 (a 4% target nets under Rassam's 3% minimum after IDX's ~1.3% costs); try +6% next.
- Pivot size `n` in `abcd` (3 now). Try 4 or 5 for bigger legs.
- ATR floor: 1.0% now. Try 0.8% or 1.5%.
- VWAP score: make `close > avwap('D')` a gate instead of a score.

## v2 (2026-11-26): re-concept for IDX (D-076)
- 2026-11-26 · v2 · the trigger is kept; around it: breadth gate (over 50%, session before), at least 3 of 6 strong-stock checks, 3 ATR stop, no target, exit on a close under the 70-bar EMA. Why: [[2026-11-26 Why known setups fail on IDX]]
  (the market's breadth decides whether a long entry pays; tight stops and fixed targets sell IDX's few large winners).
- v1 archived (Tester archive, restorable). All IDX (838 stocks), intraday, junk filter on, OOS = last 30% of each stock.

| Version | Job | OOS trades | Win % | Exp R (OOS / IS) | PF | Pooled DD | Pooled return | MC median | Demo account | 2x costs R | Gates | Grade |
|---|---|---|---|---|---|---|---|---|---|---|---|---|

| v2 | `56ab50b4cefa` | 26 | 34.6 | -0.103 / 0.200 | 0.72 | 4.7% | -2.7% | -2.7% | -1.5% | 0.058 | 2/6 | F |

What we learned (v2):
- Demo account n/a → -1.5% (drawdown 0.0% → 3.5%); out-of-sample expectancy n/aR → -0.103R on n/a → 26 trades; grade none → F.
- Failed gates now: min_trades, min_profit_factor, min_expectancy_r, min_oos_to_is_ratio. By entry year: 2026 -0.10R (26).
- Only 26 out-of-sample trades: the market filter keeps it out of a falling market, so the sample is thin. Read the grade with that in mind.
- Still F: positive in-sample with the new design, at or below zero in the April to November 2026 test window, which had more than half of stocks above their 200-day average on 2% of sessions. The losses are far smaller than v1's; it is not an edge.
- Held for days, not hours: after one session no hourly signal on IDX clears the 0.6% round trip.
- Candidate only: the design was chosen with out-of-sample results in view (see the research note). No forward test yet. Tick size not modelled.

## v3 (2026-11-26): round 3 (D-079)
- 2026-11-26 · v3 · three entry filters shared by all seven hourly strategies: `breadth(20) < 0.65` (not a late-rally entry), ATR rank under 75 (calm volatility), last session's volume under 2x the 20-session average (no volume climax). Entry rules and confluences otherwise as v2. Evidence and the conditions that did
  not hold: [[2026-11-26 Why known setups fail on IDX]], section "Round 3".
- v3 replaces v2 (v2 in the Tester archive). All IDX (838 stocks), intraday, junk filter on, OOS = last 30% of each stock.

| Version | Job | OOS trades | Win % | Exp R (OOS / IS) | PF | Pooled DD | Pooled return | MC median | Demo account | Demo DD | 2x costs R | Stocks positive | Gates | Grade |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| v2 | `56ab50b4cefa` | 26 | 34.6 | -0.103 / 0.200 | 0.72 | 4.7% | -2.7% | -2.7% | -1.5% | 3.5% | 0.058 | 37.5% | 2/6 | F |
| v3 | `7f2a57205763` | 4 | 75.0 | 0.194 / 0.375 | 3.44 | 0.3% | +0.8% | +0.8% | +0.8% | 0.3% | 0.263 | 75.0% | 5/6 | D |

What we learned (v3):
- Demo account -1.5% → +0.8% (drawdown 3.5% → 0.3%); out-of-sample expectancy -0.103R → 0.194R on 26 → 4 trades; win rate 34.6% → 75.0%; grade F → D.
- Failed gates: min_trades. Stocks with a positive result: 75.0% (the cap at C lifts at 50% with a positive median stock).
- 4 out-of-sample trades: under the 100-trade gate, and under 30 the grade rule reads it as too thin to trust.
- Candidate only: found in-sample by a research agent, looked at out of sample at most twice, then run once as an official batch. No forward test yet.

## Concepts used (linked 2026-12-05)
From the rules' DSL calls, joined to the concept library (`config/concepts.yaml`, `python -m edgewise concepts`).
- `strategies/idx-intraday-abcd-reversal-v3.yaml`: [[Time-Series Momentum]] · [[Volatility Estimators]] · [[Market Breadth]]

## Round 13 (2026-12-11): replay on bars it was never tuned on (D-186)
`strategies/idx-intraday-abcd-reversal-v3.yaml`, unchanged, on IDX hourly bars 2020-04-16 to 2023-01-06 (the app's own hourly
cache starts 2024-12, where this rule was designed), the live scan's top 60 rebuilt for each day, fees plus one tick a
fill: 25 trades, 16.0% wins against a 15.2% break-even, +0.023R a trade, profit factor 1.06, demo account +0.5%, −0.19R at 2× costs; positive inside the noise of 25 trades: the day-clustered 5th percentile is −0.41R and it is negative without its best 5% of stocks. **It fails**
the rule set before the run (mean R above 0, day-clustered 5th percentile above 0, profit factor 1.3 or more, positive
at 2× costs). A limit 0.5 ATR below the signal filled the worse trades (W2). Status not changed: whether the
hourly strategies stay in the scan is Rassam's call. [[2026-12-11 Strategies round 13]]
