---
type: strategy
status: backtesting
market: idx
symbols: [IDX:BBRI, IDX:BBCA, IDX:BMRI, IDX:TLKM, IDX:ASII]
timeframe: 1h
yaml: strategies/idx-intraday-squeeze-release-v3.yaml
tags: [strategy, intraday, idx, volatility]
source: claude
updated: 2026-12-11
---
# IDX Intraday Squeeze Release

Built 2026-11-26 after Rassam asked for many new IDX intraday strategies, each on its own principle (D-072). Strategy
Tester: IDX stocks, intraday mode (hourly bars, held at most 15 sessions, out on the first profitable close from
session 5). Long only.

## Hypothesis
Volatility clusters: quiet stretches end in bursts. The GARCH fits in the vault put volatility persistence at 0.97 to 0.99 on every market tested. A squeeze marks the quiet; the first close outside the band marks the burst and its direction.

## Market fit
The only strategy here built on volatility state, not on a price level or an oscillator. It needs the burst to continue for a few sessions to pay 2R.

## Rules (signal on bar close, fill at next open)
- `prev(sq, 1) > 0`
- `sq < 1`
- `close > bb_up`
- `macd_hist(close) > 0`
- Score only (does not gate): Volume expansion, `rvol(20) > 1.5`
- Stop: `{type: atr, length: 14, mult: 2.0}`. Target: `{type: rr, value: 2.0}`. Time stop: 24 hourly bars.
- Risk: 1% of equity a trade, position capped at 20% (`config/risk.yaml`). Costs: market (buy 0.15%, sell 0.25%,
  slippage, lots of 100 shares, tick sizes).

## Why it may not work
The direction of the first bar out of a squeeze is often reversed (a head fake). Volatility clustering predicts the size of the next move, not its direction: the vault measured that on Bitcoin with DVOL.

## Data limits
Yahoo keeps about two years of hourly bars, so the out-of-sample part is roughly the last seven months. Yahoo's 09:00
bar for IDX stocks has no volume (see [[IDX]]), so volume ratios on the 10:00 bar are overstated.

## Result
**LQ45, hourly bars, 2024-12 to 2026-11, out of sample (last 30%), costs in: −0.23R over 198 trades, profit factor 0.68, 17 of 44 stocks positive. Rejected: no edge after costs.** The out-of-sample months were a falling market (the IHSG lost 22% from its 60-session high), and the strategy is long only; a rising period is untested on hourly bars because Yahoo keeps two years.

See the newest "IDX Intraday Squeeze Release IDX LQ45 intraday" note in `vault/40-Backtests/` and [[Strategy Grades]].

## v2 (2026-11-26): re-concept for IDX (D-076)
- 2026-11-26 · v2 · the trigger is kept; around it: breadth gate (over 50%, session before), at least 3 of 6 strong-stock checks, 3 ATR stop, no target, exit on a close under the 70-bar EMA. Why: [[2026-11-26 Why known setups fail on IDX]]
  (the market's breadth decides whether a long entry pays; tight stops and fixed targets sell IDX's few large winners).
- v1 archived (Tester archive, restorable). All IDX (838 stocks), intraday, junk filter on, OOS = last 30% of each stock.

| Version | Job | OOS trades | Win % | Exp R (OOS / IS) | PF | Pooled DD | Pooled return | MC median | Demo account | 2x costs R | Gates | Grade |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| v1 | `db85f78aba83` | 1572 | 34.6 | -0.219 / -0.174 | 0.68 | 97.3% | -97.2% | -97.2% | -46.0% | -0.381 | 1/6 | F |
| v2 | `37408a93abd3` | 227 | 25.1 | -0.320 / 0.179 | 0.53 | 53.8% | -52.6% | -52.9% | -8.2% | -0.036 | 1/6 | F |

What we learned (v2):
- Demo account -46.0% → -8.2% (drawdown 46.0% → 12.3%); out-of-sample expectancy -0.219R → -0.320R on 1572 → 227 trades; grade F → F.
- Failed gates now: min_profit_factor, max_drawdown_pct, min_expectancy_r, min_oos_to_is_ratio, must_survive_2x_costs. By entry year: 2026 -0.32R (227).
- Still F: positive in-sample with the new design, at or below zero in the April to November 2026 test window, which had more than half of stocks above their 200-day average on 2% of sessions. The losses are far smaller than v1's; it is not an edge.
- Held for days, not hours: after one session no hourly signal on IDX clears the 0.6% round trip.
- Candidate only: the design was chosen with out-of-sample results in view (see the research note). No forward test yet. Tick size not modelled.

## v3 (2026-11-26): round 3 (D-079)
- 2026-11-26 · v3 · three entry filters shared by all seven hourly strategies: `breadth(20) < 0.65` (not a late-rally entry), ATR rank under 75 (calm volatility), last session's volume under 2x the 20-session average (no volume climax). Entry rules and confluences otherwise as v2. Evidence and the conditions that did
  not hold: [[2026-11-26 Why known setups fail on IDX]], section "Round 3".
- v3 replaces v2 (v2 in the Tester archive). All IDX (838 stocks), intraday, junk filter on, OOS = last 30% of each stock.

| Version | Job | OOS trades | Win % | Exp R (OOS / IS) | PF | Pooled DD | Pooled return | MC median | Demo account | Demo DD | 2x costs R | Stocks positive | Gates | Grade |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| v2 | `37408a93abd3` | 227 | 25.1 | -0.320 / 0.179 | 0.53 | 53.8% | -52.6% | -52.9% | -8.2% | 12.3% | -0.036 | 23.6% | 1/6 | F |
| v3 | `2b5f757392a6` | 50 | 38.0 | 0.039 / 0.552 | 1.08 | 8.3% | +1.5% | +1.2% | +3.2% | 4.4% | 0.339 | 39.1% | 2/6 | D |

What we learned (v3):
- Demo account -8.2% → +3.2% (drawdown 12.3% → 4.4%); out-of-sample expectancy -0.320R → 0.039R on 227 → 50 trades; win rate 25.1% → 38.0%; grade F → D.
- Failed gates: min_trades, min_profit_factor, min_expectancy_r, min_oos_to_is_ratio. Stocks with a positive result: 39.1% (the cap at C lifts at 50% with a positive median stock).
- 50 out-of-sample trades: under the 100-trade gate.
- Candidate only: found in-sample by a research agent, looked at out of sample at most twice, then run once as an official batch. No forward test yet.

## v4: SL+ rejected (2026-11-29, [[2026-11-29 Crypto strategies round 3, managed exits]])
SL+ looked better in sample (demo +56.2% against +52.9%, win rate 49.5% against 37.4%) and worse out of sample: +0.010R and
demo -2.8%, against +0.103R and +2.9% for v3, on 51 trades each. v3 stays (D).

## Concepts used (linked 2026-12-05)
From the rules' DSL calls, joined to the concept library (`config/concepts.yaml`, `python -m edgewise concepts`).
- `strategies/idx-intraday-squeeze-release-v3.yaml`: [[Time-Series Momentum]] · [[MACD]] · [[Volatility Estimators]] · [[Market Breadth]]

## Round 13 (2026-12-11): replay on bars it was never tuned on (D-186)
`strategies/idx-intraday-squeeze-release-v3.yaml`, unchanged, on IDX hourly bars 2020-04-16 to 2023-01-06 (the app's own hourly
cache starts 2024-12, where this rule was designed), the live scan's top 60 rebuilt for each day, fees plus one tick a
fill: 75 trades, 34.7% wins against a 32.2% break-even, +0.075R a trade, profit factor 1.12, demo account +15.1%, −0.17R at 2× costs; positive inside the noise of 75 trades: the day-clustered 5th percentile is −0.37R, it is −0.16R without its best 5% of stocks, and 15% of same-stock random draws do as well. **It fails**
the rule set before the run (mean R above 0, day-clustered 5th percentile above 0, profit factor 1.3 or more, positive
at 2× costs). A limit 0.5 ATR below the signal filled the worse trades (W2). Status not changed: whether the
hourly strategies stay in the scan is Rassam's call. [[2026-12-11 Strategies round 13]]
