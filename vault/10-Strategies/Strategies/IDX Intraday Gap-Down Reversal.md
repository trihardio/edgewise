---
type: strategy
status: retired
market: idx
symbols: [IDX:BBRI, IDX:BBCA, IDX:BMRI, IDX:TLKM, IDX:ASII]
timeframe: 1h
yaml: strategies/idx-intraday-gap-down-reversal-v3.yaml
tags: [strategy, intraday, idx, gap]
source: claude
updated: 2026-12-11
---
# IDX Intraday Gap-Down Reversal

**Retired on 2026-12-25 (round 22, D-247):** 2026-12-25 (round 22), do not trade: makes only 0.06R a trade over its 71 newest trades and loses 0.13R at double costs; over both test periods it lost 10.4% a year with a 56.5% worst fall (All IDX, sold by the 5 and 15 day limits of D-064). Was: backtesting

Built 2026-11-26 after Rassam asked for many new IDX intraday strategies, each on its own principle (D-072). Strategy
Tester: IDX stocks, intraday mode (hourly bars, held at most 15 sessions, out on the first profitable close from
session 5). Long only.

## Hypothesis
A gap down on no stock-specific news is mostly the overnight US move arriving at the open. The brief's model measured that the IHSG's reaction to the US night is concentrated in the opening gap. If buyers lift the stock back above its open within two hours, the gap was the low of the day.

## Market fit
Uses the one thing the IHSG direction study found: overnight news is priced at the open, not after it. A stock in an uptrend that refuses to stay down after such an open is being accumulated.

## Rules (signal on bar close, fill at next open)
- `hour('Asia/Jakarta') == 10`
- `gap_pct <= -1.5`
- `close > day_open`
- `close > ma120`
- Score only (does not gate): Volume above average, `rvol(20) > 1.2`
- Stop: `{type: expr, value: "close - day_low('Asia/Jakarta') + 0.25 * atr(14)"}`. Target: `{type: rr, value: 2.0}`. Time stop: 12 hourly bars.
- Risk: 1% of equity a trade, position capped at 20% (`config/risk.yaml`). Costs: market (buy 0.15%, sell 0.25%,
  slippage, lots of 100 shares, tick sizes).

## Why it may not work
A gap on real company news (earnings, a suspension notice, a rights issue) keeps falling; hourly bars cannot tell the two apart. Few signals: gaps of 1.5% in liquid names are rare.

## Data limits
Yahoo keeps about two years of hourly bars, so the out-of-sample part is roughly the last seven months. Yahoo's 09:00
bar for IDX stocks has no volume (see [[IDX]]), so volume ratios on the 10:00 bar are overstated.

## Result
**LQ45, hourly bars, 2024-12 to 2026-11, out of sample (last 30%), costs in: −0.12R over 20 trades, profit factor 0.75, 7 of 16 stocks positive: too few trades to judge (the gate needs 100). Not judged yet.** The out-of-sample months were a falling market (the IHSG lost 22% from its 60-session high), and the strategy is long only; a rising period is untested on hourly bars because Yahoo keeps two years.

See the newest "IDX Intraday Gap-Down Reversal IDX LQ45 intraday" note in `vault/40-Backtests/` and [[Strategy Grades]].

## v2 (2026-11-26): re-concept for IDX (D-076)
- 2026-11-26 · v2 · the trigger is kept; around it: breadth gate (over 40%, session before), at least 3 of 6 strong-stock checks, 3 ATR stop, no target, exit on a close under the 70-bar EMA. Why: [[2026-11-26 Why known setups fail on IDX]]
  (the market's breadth decides whether a long entry pays; tight stops and fixed targets sell IDX's few large winners).
- v1 archived (Tester archive, restorable). All IDX (838 stocks), intraday, junk filter on, OOS = last 30% of each stock.

| Version | Job | OOS trades | Win % | Exp R (OOS / IS) | PF | Pooled DD | Pooled return | MC median | Demo account | 2x costs R | Gates | Grade |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| v1 | `ca0e7275c9e1` | 323 | 37.5 | -0.119 / -0.015 | 0.77 | 44.3% | -33.4% | -33.8% | -19.5% | -0.215 | 1/6 | F |
| v2 | `cca6719f8cf9` | 52 | 48.1 | 0.207 / 0.038 | 1.55 | 6.2% | +10.9% | +10.0% | +10.6% | -0.001 | 4/6 | D |

What we learned (v2):
- Demo account -19.5% → +10.6% (drawdown 20.9% → 3.8%); out-of-sample expectancy -0.119R → 0.207R on 323 → 52 trades; grade F → D.
- Failed gates now: min_trades, must_survive_2x_costs. By entry year: 2026 0.21R (52).
- Only 52 out-of-sample trades: the market filter keeps it out of a falling market, so the sample is thin. Read the grade with that in mind.
- Held for days, not hours: after one session no hourly signal on IDX clears the 0.6% round trip.
- Candidate only: the design was chosen with out-of-sample results in view (see the research note). No forward test yet. Tick size not modelled.

## v3 (2026-11-26): round 3 (D-079)
- 2026-11-26 · v3 · the exit on a close under the 70-bar EMA is removed (it fired on 61 of 153 in-sample trades at -0.42R). Entry rules and confluences otherwise as v2. Evidence and the conditions that did
  not hold: [[2026-11-26 Why known setups fail on IDX]], section "Round 3".
- v3 replaces v2 (v2 in the Tester archive). All IDX (838 stocks), intraday, junk filter on, OOS = last 30% of each stock.

| Version | Job | OOS trades | Win % | Exp R (OOS / IS) | PF | Pooled DD | Pooled return | MC median | Demo account | Demo DD | 2x costs R | Stocks positive | Gates | Grade |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| v2 | `cca6719f8cf9` | 52 | 48.1 | 0.207 / 0.038 | 1.55 | 6.2% | +10.9% | +10.0% | +10.6% | 3.8% | -0.001 | 46.9% | 4/6 | D |
| v3 | `d8c031ec46f9` | 51 | 64.7 | 0.355 / 0.128 | 2.01 | 3.0% | +19.2% | +19.2% | +11.1% | 2.9% | 0.105 | 64.6% | 5/6 | C |

What we learned (v3):
- Demo account +10.6% → +11.1% (drawdown 3.8% → 2.9%); out-of-sample expectancy 0.207R → 0.355R on 52 → 51 trades; win rate 48.1% → 64.7%; grade D → C.
- Failed gates: min_trades. Stocks with a positive result: 64.6% (the cap at C lifts at 50% with a positive median stock).
- 51 out-of-sample trades: under the 100-trade gate.
- Candidate only: found in-sample by a research agent, looked at out of sample at most twice, then run once as an official batch. No forward test yet.

## Concepts used (linked 2026-12-05)
From the rules' DSL calls, joined to the concept library (`config/concepts.yaml`, `python -m lemma concepts`).
- `strategies/idx-intraday-gap-down-reversal-v3.yaml`: [[Time-Series Momentum]] · [[Market Breadth]]
- `strategies/idx-intraday-gap-down-reversal-v4.yaml`: [[Time-Series Momentum]] · [[Market Breadth]]

## Round 13 (2026-12-11): replay on bars it was never tuned on (D-186)
`strategies/idx-intraday-gap-down-reversal-v3.yaml`, unchanged, on IDX hourly bars 2020-04-16 to 2023-01-06 (the app's own hourly
cache starts 2024-12, where this rule was designed), the live scan's top 60 rebuilt for each day, fees plus one tick a
fill: 105 trades, 39.0% wins against a 59.2% break-even, −0.359R a trade, profit factor 0.44, demo account −23.8%, −0.52R at 2× costs; negative in every year of the window. **It fails**
the rule set before the run (mean R above 0, day-clustered 5th percentile above 0, profit factor 1.3 or more, positive
at 2× costs). A 3R target with the soft time stop removed (W2) qualified on design and failed its held-back look (−0.44R on 31 trades). `pdc()` was empty on Mondays and after holidays until D-186; with that fixed (diagnostic) the replay is still −0.199R. A limit 0.5 ATR below the signal filled the worse trades (W2). Status not changed: whether the
hourly strategies stay in the scan is Rassam's call. [[2026-12-11 Strategies round 13]]
