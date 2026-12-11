---
type: strategy
status: backtesting
market: idx
symbols: [IDX:BBRI, IDX:BBCA, IDX:BMRI, IDX:TLKM, IDX:ASII]
timeframe: 1h
yaml: strategies/idx-intraday-opening-range-break-v3.yaml
tags: [strategy, intraday, idx, opening-range]
source: claude
updated: 2026-12-11
---
# IDX Intraday Opening Range Break

Built 2026-11-26 after Rassam asked for many new IDX intraday strategies, each on its own principle (D-072). Strategy
Tester: IDX stocks, intraday mode (hourly bars, held at most 15 sessions, out on the first profitable close from
session 5). Long only.

## Hypothesis
The first hour sets a range while overnight orders clear. A close above that range later in the morning means buyers absorbed the opening supply and still want more. The stop is the day's low: if price returns there, the break was false.

## Market fit
The vault measured that the day's high falls in the first hour on 64% of IDX stock-days, so most opening-range breaks should fail. This strategy tests the minority: breaks that come with volume in a stock already trending up. Expect a low win rate; it lives or dies on the 2R target.

## Rules (signal on bar close, fill at next open)
- `hour('Asia/Jakarta') >= 10`
- `hour('Asia/Jakarta') <= 11`
- `close > or_high`
- `close > ema35`
- `rvol(20) > 1.2`
- Score only (does not gate): Trend has strength (ADX above 20), `adx(14) > 20`
- Stop: `{type: expr, value: "max(close - day_low('Asia/Jakarta'), atr(14))"}`. Target: `{type: rr, value: 2.0}`. Time stop: 12 hourly bars.
- Risk: 1% of equity a trade, position capped at 20% (`config/risk.yaml`). Costs: market (buy 0.15%, sell 0.25%,
  slippage, lots of 100 shares, tick sizes).

## Why it may not work
Works against a measured tendency (the first hour usually holds the day's high). A 0.6% round trip eats a third of a 2% win.

## Data limits
Yahoo keeps about two years of hourly bars, so the out-of-sample part is roughly the last seven months. Yahoo's 09:00
bar for IDX stocks has no volume (see [[IDX]]), so volume ratios on the 10:00 bar are overstated.

## Result
**LQ45, hourly bars, 2024-12 to 2026-11, out of sample (last 30%), costs in: −0.22R over 416 trades, profit factor 0.57, 10 of 44 stocks positive. Rejected: no edge after costs.** The out-of-sample months were a falling market (the IHSG lost 22% from its 60-session high), and the strategy is long only; a rising period is untested on hourly bars because Yahoo keeps two years.

See the newest "IDX Intraday Opening Range Break IDX LQ45 intraday" note in `vault/40-Backtests/` and [[Strategy Grades]].

## v2 (2026-11-26): re-concept for IDX (D-076)
- 2026-11-26 · v2 · the trigger is kept; around it: breadth gate (over 50%, session before), at least 3 of 6 strong-stock checks, 3 ATR stop, no target, exit on a close under the 70-bar EMA. Why: [[2026-11-26 Why known setups fail on IDX]]
  (the market's breadth decides whether a long entry pays; tight stops and fixed targets sell IDX's few large winners).
- v1 archived (Tester archive, restorable). All IDX (838 stocks), intraday, junk filter on, OOS = last 30% of each stock.

| Version | Job | OOS trades | Win % | Exp R (OOS / IS) | PF | Pooled DD | Pooled return | MC median | Demo account | 2x costs R | Gates | Grade |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| v1 | `5ab7c8fb91e7` | 2594 | 37.2 | -0.171 / -0.067 | 0.67 | 99.1% | -99.0% | -99.0% | -42.9% | -0.251 | 1/6 | F |
| v2 | `2ecf1f1a131f` | 351 | 37.3 | 0.051 / 0.255 | 1.09 | 33.4% | +13.5% | +13.1% | +1.4% | 0.110 | 2/6 | F |

What we learned (v2):
- Demo account -42.9% → +1.4% (drawdown 43.5% → 13.2%); out-of-sample expectancy -0.171R → 0.051R on 2594 → 351 trades; grade F → F.
- Failed gates now: min_profit_factor, max_drawdown_pct, min_expectancy_r, min_oos_to_is_ratio. By entry year: 2026 0.05R (351).
- Still F: positive in-sample with the new design, at or below zero in the April to November 2026 test window, which had more than half of stocks above their 200-day average on 2% of sessions. The losses are far smaller than v1's; it is not an edge.
- Held for days, not hours: after one session no hourly signal on IDX clears the 0.6% round trip.
- Candidate only: the design was chosen with out-of-sample results in view (see the research note). No forward test yet. Tick size not modelled.

## v3 (2026-11-26): round 3 (D-079)
- 2026-11-26 · v3 · three entry filters shared by all seven hourly strategies: `breadth(20) < 0.65` (not a late-rally entry), ATR rank under 75 (calm volatility), last session's volume under 2x the 20-session average (no volume climax). Entry rules and confluences otherwise as v2. Evidence and the conditions that did
  not hold: [[2026-11-26 Why known setups fail on IDX]], section "Round 3".
- v3 replaces v2 (v2 in the Tester archive). All IDX (838 stocks), intraday, junk filter on, OOS = last 30% of each stock.

| Version | Job | OOS trades | Win % | Exp R (OOS / IS) | PF | Pooled DD | Pooled return | MC median | Demo account | Demo DD | 2x costs R | Stocks positive | Gates | Grade |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| v2 | `2ecf1f1a131f` | 351 | 37.3 | 0.051 / 0.255 | 1.09 | 33.4% | +13.5% | +13.1% | +1.4% | 13.2% | 0.110 | 37.3% | 2/6 | F |
| v3 | `e080620f828e` | 66 | 48.5 | 0.330 / 0.577 | 1.74 | 5.0% | +23.1% | +22.8% | +4.5% | 3.6% | 0.406 | 43.1% | 5/6 | C |

What we learned (v3):
- Demo account +1.4% → +4.5% (drawdown 13.2% → 3.6%); out-of-sample expectancy 0.051R → 0.330R on 351 → 66 trades; win rate 37.3% → 48.5%; grade F → C.
- Failed gates: min_trades. Stocks with a positive result: 43.1% (the cap at C lifts at 50% with a positive median stock).
- 66 out-of-sample trades: under the 100-trade gate.
- Candidate only: found in-sample by a research agent, looked at out of sample at most twice, then run once as an official batch. No forward test yet.

## Concepts used (linked 2026-12-05)
From the rules' DSL calls, joined to the concept library (`config/concepts.yaml`, `python -m edgewise concepts`).
- `strategies/idx-intraday-opening-range-break-v3.yaml`: [[Time-Series Momentum]] · [[High-Volume Return Premium]] · [[Volatility Estimators]] · [[Market Breadth]]

## Round 13 (2026-12-11): replay on bars it was never tuned on (D-186)
`strategies/idx-intraday-opening-range-break-v3.yaml`, unchanged, on IDX hourly bars 2020-04-16 to 2023-01-06 (the app's own hourly
cache starts 2024-12, where this rule was designed), the live scan's top 60 rebuilt for each day, fees plus one tick a
fill: 141 trades, 28.4% wins against a 40.1% break-even, −0.280R a trade, profit factor 0.59, demo account −10.0%, −0.56R at 2× costs; +0.09R in 2020, −0.48R in 2021, −0.31R in 2022. **It fails**
the rule set before the run (mean R above 0, day-clustered 5th percentile above 0, profit factor 1.3 or more, positive
at 2× costs). A limit 0.5 ATR below the signal filled the worse trades (W2). Status not changed: whether the
hourly strategies stay in the scan is Rassam's call. [[2026-12-11 Strategies round 13]]
