---
type: strategy
status: retired
market: idx
symbols: [IDX:BBRI, IDX:BBCA, IDX:BMRI, IDX:TLKM, IDX:ASII]
timeframe: 1h
yaml: strategies/idx-intraday-rsi2-snapback-v3.yaml
tags: [strategy, intraday, idx, mean-reversion]
source: claude
updated: 2026-12-11
---
# IDX Intraday RSI-2 Snapback

**Retired on 2026-12-25 (round 22, D-247):** 2026-12-25 (round 22), do not trade: loses 0.01R a trade over its 94 newest trades, and 0.31R at double costs (All IDX, sold by the 5 and 15 day limits of D-064). Was: backtesting

Built 2026-11-26 after Rassam asked for many new IDX intraday strategies, each on its own principle (D-072). Strategy
Tester: IDX stocks, intraday mode (hourly bars, held at most 15 sessions, out on the first profitable close from
session 5). Long only.

## Hypothesis
Short, sharp sell-offs in a stock that is otherwise rising are mostly liquidity events: someone had to sell. Price tends to return to its short average within a few hours.

## Market fit
Mean reversion with a wide stop and a quick exit. The vault's study found RSI(14) under 30 on IDX daily bars gave +19.6 points out of sample but only +3.4 in sample, an unstable lead; this is a different, much shorter RSI on hourly bars and has to earn its own result.

## Rules (signal on bar close, fill at next open)
- `close > ma200`
- `rsi2 < 8`
- `hour('Asia/Jakarta') >= 10`
- Score only (does not gate): Two standard deviations under its 20-bar mean, `zscore(close, 20) < -2`
- Stop: `{type: atr, length: 14, mult: 2.5}`. Target: `{type: none}`. Time stop: 18 hourly bars. Early exit: `close > ma5`.
- Risk: 1% of equity a trade, position capped at 20% (`config/risk.yaml`). Costs: market (buy 0.15%, sell 0.25%,
  slippage, lots of 100 shares, tick sizes).

## Why it may not work
Many small wins and a few full-stop losses. A win of 1 to 2% leaves little after a 0.6% round trip, and Rassam's intraday minimum is 3% a winning trade.

## Data limits
Yahoo keeps about two years of hourly bars, so the out-of-sample part is roughly the last seven months. Yahoo's 09:00
bar for IDX stocks has no volume (see [[IDX]]), so volume ratios on the 10:00 bar are overstated.

## Result
**LQ45, hourly bars, 2024-12 to 2026-11, out of sample (last 30%), costs in: −0.23R over 549 trades, profit factor 0.28, 2 of 45 stocks positive. Rejected: no edge after costs.** The out-of-sample months were a falling market (the IHSG lost 22% from its 60-session high), and the strategy is long only; a rising period is untested on hourly bars because Yahoo keeps two years.

See the newest "IDX Intraday RSI-2 Snapback IDX LQ45 intraday" note in `vault/40-Backtests/` and [[Strategy Grades]].

## v2 (2026-11-26): re-concept for IDX (D-076)
- 2026-11-26 · v2 · the trigger is kept; around it: breadth gate (over 50%, session before), at least 3 of 6 strong-stock checks, 3 ATR stop, no target, exit on a close under the 70-bar EMA. Why: [[2026-11-26 Why known setups fail on IDX]]
  (the market's breadth decides whether a long entry pays; tight stops and fixed targets sell IDX's few large winners).
- v1 archived (Tester archive, restorable). All IDX (838 stocks), intraday, junk filter on, OOS = last 30% of each stock.

| Version | Job | OOS trades | Win % | Exp R (OOS / IS) | PF | Pooled DD | Pooled return | MC median | Demo account | 2x costs R | Gates | Grade |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| v1 | `11382a0801ba` | 4105 | 41.8 | -0.157 / -0.125 | 0.42 | 99.9% | -99.9% | -99.8% | -46.9% | -0.281 | 1/6 | F |
| v2 | `2f71cd2e9d62` | 451 | 32.6 | -0.074 / 0.033 | 0.81 | 36.7% | -30.1% | -30.3% | -7.9% | -0.076 | 1/6 | F |

What we learned (v2):
- Demo account -46.9% → -7.9% (drawdown 46.9% → 9.3%); out-of-sample expectancy -0.157R → -0.074R on 4105 → 451 trades; grade F → F.
- Failed gates now: min_profit_factor, max_drawdown_pct, min_expectancy_r, min_oos_to_is_ratio, must_survive_2x_costs. By entry year: 2026 -0.07R (451).
- Still F: positive in-sample with the new design, at or below zero in the April to November 2026 test window, which had more than half of stocks above their 200-day average on 2% of sessions. The losses are far smaller than v1's; it is not an edge.
- Held for days, not hours: after one session no hourly signal on IDX clears the 0.6% round trip.
- Candidate only: the design was chosen with out-of-sample results in view (see the research note). No forward test yet. Tick size not modelled.

## v3 (2026-11-26): round 3 (D-079)
- 2026-11-26 · v3 · three entry filters shared by all seven hourly strategies: `breadth(20) < 0.65` (not a late-rally entry), ATR rank under 75 (calm volatility), last session's volume under 2x the 20-session average (no volume climax); and the trend exit uses the 140-bar EMA (was 70). Entry rules and confluences otherwise as v2. Evidence and the conditions that did
  not hold: [[2026-11-26 Why known setups fail on IDX]], section "Round 3".
- v3 replaces v2 (v2 in the Tester archive). All IDX (838 stocks), intraday, junk filter on, OOS = last 30% of each stock.

| Version | Job | OOS trades | Win % | Exp R (OOS / IS) | PF | Pooled DD | Pooled return | MC median | Demo account | Demo DD | 2x costs R | Stocks positive | Gates | Grade |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| v2 | `2f71cd2e9d62` | 451 | 32.6 | -0.074 / 0.033 | 0.81 | 36.7% | -30.1% | -30.3% | -7.9% | 9.3% | -0.076 | 33.9% | 1/6 | F |
| v3 | `f57175d2dcc3` | 93 | 41.9 | 0.147 / 0.178 | 1.32 | 11.0% | +13.4% | +13.2% | -1.8% | 8.5% | 0.068 | 40.5% | 4/6 | D |

What we learned (v3):
- Demo account -7.9% → -1.8% (drawdown 9.3% → 8.5%); out-of-sample expectancy -0.074R → 0.147R on 451 → 93 trades; win rate 32.6% → 41.9%; grade F → D.
- Failed gates: min_trades, min_expectancy_r. Stocks with a positive result: 40.5% (the cap at C lifts at 50% with a positive median stock).
- 93 out-of-sample trades: under the 100-trade gate.
- Candidate only: found in-sample by a research agent, looked at out of sample at most twice, then run once as an official batch. No forward test yet.

## Concepts used (linked 2026-12-05)
From the rules' DSL calls, joined to the concept library (`config/concepts.yaml`, `python -m lemma concepts`).
- `strategies/idx-intraday-rsi2-snapback-v3.yaml`: [[Time-Series Momentum]] · [[RSI]] · [[Volatility Estimators]] · [[Market Breadth]]

## Round 13 (2026-12-11): replay on bars it was never tuned on (D-186)
`strategies/idx-intraday-rsi2-snapback-v3.yaml`, unchanged, on IDX hourly bars 2020-04-16 to 2023-01-06 (the app's own hourly
cache starts 2024-12, where this rule was designed), the live scan's top 60 rebuilt for each day, fees plus one tick a
fill: 367 trades, 28.9% wins against a 43.3% break-even, −0.318R a trade, profit factor 0.53, demo account −33.5%, −0.55R at 2× costs; −0.21R in 2020, −0.32R in 2021, −0.46R in 2022. **It fails**
the rule set before the run (mean R above 0, day-clustered 5th percentile above 0, profit factor 1.3 or more, positive
at 2× costs). A 3R target with the soft time stop removed (W2) qualified on design and failed its held-back look (−0.54R, 14.9% wins against a 32.1% break-even). A limit 0.5 ATR below the signal filled the worse trades (W2). Status not changed: whether the
hourly strategies stay in the scan is Rassam's call. [[2026-12-11 Strategies round 13]]
