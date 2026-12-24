---
type: strategy
status: retired
market: idx
symbols: [IDX:BBRI, IDX:BBCA, IDX:BMRI, IDX:TLKM, IDX:ASII]
timeframe: 1h
yaml: strategies/idx-intraday-prior-day-high-break-v3.yaml
tags: [strategy, intraday, idx, breakout]
source: claude
updated: 2026-12-11
---
# IDX Intraday Prior-Day High Break

**Retired on 2026-12-25 (round 22, D-247):** 2026-12-25 (round 22), do not trade: loses 0.01R a trade over its 71 newest trades, and 0.29R at double costs (All IDX, sold by the 5 and 15 day limits of D-064). Was: backtesting

Built 2026-11-26 after Rassam asked for many new IDX intraday strategies, each on its own principle (D-072). Strategy
Tester: IDX stocks, intraday mode (hourly bars, held at most 15 sessions, out on the first profitable close from
session 5). Long only.

## Hypothesis
Yesterday's high is where yesterday's buyers gave up. A close above it during the session, on a move that is already directional, puts every seller of the last day at a loss and brings in breakout buyers.

## Market fit
IDX mid and large caps trend for days once they clear a prior day's range on news or foreign buying. The ADX and efficiency filters keep out the choppy days when price pokes above the high and falls back.

## Rules (signal on bar close, fill at next open)
- `crosses_above(close, y_high)`
- `hour('Asia/Jakarta') >= 10`
- `adx(14) > 20`
- `efficiency(close, 12) > 0.35`
- Score only (does not gate): Volume expansion, `rvol(20) > 1.5`
- Stop: `{type: atr, length: 14, mult: 2.0}`. Target: `{type: percent, value: 5}`. Time stop: 30 hourly bars. Early exit: `close < pdl()`.
- Risk: 1% of equity a trade, position capped at 20% (`config/risk.yaml`). Costs: market (buy 0.15%, sell 0.25%,
  slippage, lots of 100 shares, tick sizes).

## Why it may not work
The level study on the IHSG found swing highs and 60-session highs give way more often than they hold, which is the direction this trade needs, but that was the index on daily bars, not single stocks on hourly bars.

## Data limits
Yahoo keeps about two years of hourly bars, so the out-of-sample part is roughly the last seven months. Yahoo's 09:00
bar for IDX stocks has no volume (see [[IDX]]), so volume ratios on the 10:00 bar are overstated.

## Result
**LQ45, hourly bars, 2024-12 to 2026-11, out of sample (last 30%), costs in: −0.32R over 231 trades, profit factor 0.57, 12 of 44 stocks positive. Rejected: no edge after costs.** The out-of-sample months were a falling market (the IHSG lost 22% from its 60-session high), and the strategy is long only; a rising period is untested on hourly bars because Yahoo keeps two years.

See the newest "IDX Intraday Prior-Day High Break IDX LQ45 intraday" note in `vault/40-Backtests/` and [[Strategy Grades]].

## v2 (2026-11-26): re-concept for IDX (D-076)
- 2026-11-26 · v2 · the trigger is kept; around it: breadth gate (over 50%, session before), at least 3 of 6 strong-stock checks, 3 ATR stop, no target, exit on a close under the 70-bar EMA. Why: [[2026-11-26 Why known setups fail on IDX]]
  (the market's breadth decides whether a long entry pays; tight stops and fixed targets sell IDX's few large winners).
- v1 archived (Tester archive, restorable). All IDX (838 stocks), intraday, junk filter on, OOS = last 30% of each stock.

| Version | Job | OOS trades | Win % | Exp R (OOS / IS) | PF | Pooled DD | Pooled return | MC median | Demo account | 2x costs R | Gates | Grade |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| v1 | `76e67b4aed3a` | 1809 | 41.7 | -0.187 / -0.170 | 0.69 | 97.0% | -97.0% | -97.0% | -35.1% | -0.363 | 1/6 | F |
| v2 | `b7ef34665e2e` | 303 | 32.0 | -0.169 / 0.084 | 0.74 | 56.6% | -42.1% | -42.8% | -0.5% | -0.084 | 1/6 | F |

What we learned (v2):
- Demo account -35.1% → -0.5% (drawdown 35.4% → 8.0%); out-of-sample expectancy -0.187R → -0.169R on 1809 → 303 trades; grade F → F.
- Failed gates now: min_profit_factor, max_drawdown_pct, min_expectancy_r, min_oos_to_is_ratio, must_survive_2x_costs. By entry year: 2026 -0.17R (303).
- Still F: positive in-sample with the new design, at or below zero in the April to November 2026 test window, which had more than half of stocks above their 200-day average on 2% of sessions. The losses are far smaller than v1's; it is not an edge.
- Held for days, not hours: after one session no hourly signal on IDX clears the 0.6% round trip.
- Candidate only: the design was chosen with out-of-sample results in view (see the research note). No forward test yet. Tick size not modelled.

## v3 (2026-11-26): round 3 (D-079)
- 2026-11-26 · v3 · three entry filters shared by all seven hourly strategies: `breadth(20) < 0.65` (not a late-rally entry), ATR rank under 75 (calm volatility), last session's volume under 2x the 20-session average (no volume climax). Entry rules and confluences otherwise as v2. Evidence and the conditions that did
  not hold: [[2026-11-26 Why known setups fail on IDX]], section "Round 3".
- v3 replaces v2 (v2 in the Tester archive). All IDX (838 stocks), intraday, junk filter on, OOS = last 30% of each stock.

| Version | Job | OOS trades | Win % | Exp R (OOS / IS) | PF | Pooled DD | Pooled return | MC median | Demo account | Demo DD | 2x costs R | Stocks positive | Gates | Grade |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| v2 | `b7ef34665e2e` | 303 | 32.0 | -0.169 / 0.084 | 0.74 | 56.6% | -42.1% | -42.8% | -0.5% | 8.0% | -0.084 | 30.4% | 1/6 | F |
| v3 | `851482209cee` | 62 | 43.5 | 0.192 / 0.239 | 1.37 | 7.0% | +11.8% | +11.2% | +3.7% | 3.6% | 0.091 | 47.2% | 5/6 | C |

What we learned (v3):
- Demo account -0.5% → +3.7% (drawdown 8.0% → 3.6%); out-of-sample expectancy -0.169R → 0.192R on 303 → 62 trades; win rate 32.0% → 43.5%; grade F → C.
- Failed gates: min_trades. Stocks with a positive result: 47.2% (the cap at C lifts at 50% with a positive median stock).
- 62 out-of-sample trades: under the 100-trade gate.
- Candidate only: found in-sample by a research agent, looked at out of sample at most twice, then run once as an official batch. No forward test yet.

## Concepts used (linked 2026-12-05)
From the rules' DSL calls, joined to the concept library (`config/concepts.yaml`, `python -m lemma concepts`).
- `strategies/idx-intraday-prior-day-high-break-v3.yaml`: [[Time-Series Momentum]] · [[Volatility Estimators]] · [[Market Breadth]]

## Round 13 (2026-12-11): replay on bars it was never tuned on (D-186)
`strategies/idx-intraday-prior-day-high-break-v3.yaml`, unchanged, on IDX hourly bars 2020-04-16 to 2023-01-06 (the app's own hourly
cache starts 2024-12, where this rule was designed), the live scan's top 60 rebuilt for each day, fees plus one tick a
fill: 121 trades, 30.6% wins against a 41.8% break-even, −0.282R a trade, profit factor 0.61, demo account −8.8%, −0.52R at 2× costs; it loses on its own design window too (−0.248R on 86 trades). **It fails**
the rule set before the run (mean R above 0, day-clustered 5th percentile above 0, profit factor 1.3 or more, positive
at 2× costs). `pdh()` was empty on Mondays and after holidays until D-186; with that fixed (diagnostic) signals rise and the replay is still −0.165R. A limit 0.5 ATR below the signal filled the worse trades (W2). Status not changed: whether the
hourly strategies stay in the scan is Rassam's call. [[2026-12-11 Strategies round 13]]
