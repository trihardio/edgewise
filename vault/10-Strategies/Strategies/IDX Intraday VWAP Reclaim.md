---
type: strategy
status: retired
market: idx
symbols: [IDX:BBRI, IDX:BBCA, IDX:TLKM, IDX:ASII, IDX:ADRO]
timeframe: 1h
yaml: strategies/idx-intraday-vwap-reclaim-v3.yaml
tags: [strategy, intraday, idx, vwap]
source: claude
updated: 2026-12-11
---
# IDX Intraday VWAP Reclaim

**Retired on 2026-12-25 (round 22, D-247):** 2026-12-25 (round 22), do not trade: loses 0.01R a trade over its 218 newest trades, and 0.29R at double costs (All IDX, sold by the 5 and 15 day limits of D-064). Was: backtesting

Built 2026-11-25 for Rassam to refine (he asked for strategies from Elliott waves, AB=CD and the other learned concepts, with targets of at least 3-5% a trade intraday and 10-15% swing). Concept: [[VWAP]]. Measured background: [[2026-11-24 IDX Brief day-by-day]].
Strategy Tester: grouped under IDX stocks, intraday mode. Long only, hourly bars, target +4%.

## Hypothesis
Above the day's VWAP, the average buyer of the day is in profit. A stock in an uptrend that dips under the day's VWAP and
closes back above it has absorbed the selling. Buy that reclaim, after the first hour has passed.

## Market fit
IDX stocks on the hourly chart. The vault measured that the day's high falls in the first hour on 64% of stock-days and
that buying the open buys the top of the day on average. So this waits for the first hour to pass. A 4% target needs
movement, so the hourly ATR must be at least 1% of price. Long only because IDX retail cannot short. Yahoo keeps about 2
years of hourly bars, so the test starts 2025-01-01. The tester's intraday mode caps the hold at 3 trading days (21
hourly bars).

## Rules (signal on bar close, fill at next open)
- After the first hour: `hour('Asia/Jakarta') >= 10`. The 09:00 bar never signals.
- Reclaim: the previous hourly close was under the day's VWAP (`prev(close,1) < prev(vw,1)`, `vw = avwap('D')`) and this
  close is above it (`close > vw`).
- Uptrend: `close > ema(close,70)` (70 bars, about 10 days).
- Movement: `atr(14) / close * 100 >= 1.0` (hourly ATR at least 1% of price).
- Score only (does not gate, `min_score: 0`): volume above 1.5x the 20-bar average, `rvol(20) > 1.5`.
- Stop: -2%, so a win is twice a loss. Target: +4%. Time stop: 21 hourly bars. Long only.
- Risk: 1% of equity per trade, position capped at 20% (`config/risk.yaml`).
- Costs: market (fees, slippage, IDX lot of 100 shares).

## Evidence
From [[2026-11-24 IDX Brief day-by-day]] (in-sample, liquid stocks):
- On hourly bars the day's high falls in the first hour on 64% of stock-days and the low on 54%.
- The open-to-close move averages -0.19% (Yahoo list) or -0.10% (exchange data). The overnight gap averages +0.14%.
- Dip-buying with limit orders under the close lost 0.3% to 0.6% per fill after fees. The fills are the days that keep
  falling.
- An IDX round trip with fees and one tick each way costs about 1.3%.
- Not tested there: entries after the first hour with hourly stops. This strategy is that untested case. The VWAP
  reclaim itself, the 70-bar trend and the 1% ATR floor are reasoned, not measured.

## Status
Tested 2026-11-25 on All IDX (838 stocks, intraday, hourly bars, last 2 years): **no edge.** 22,236
out-of-sample trades at -0.51R (PF 0.46, win rate 26%), average trade -1.0% net, only 22% of trades reached 3%;
liquid stocks alone -0.37R; 49 of 832 stocks positive. The VWAP reclaim after the first hour does not escape the
negative intraday drift the brief measured. Report: [[2026-11-24 IDX Intraday VWAP Reclaim IDX All IDX intraday]].

## Ideas to refine
Change one thing at a time. The YAML header gives the tunable ranges.
- Target: 3% to 5%. A 4% target leaves about 2.7% after a 1.3% round trip, under Rassam's 3% floor, so try 5%.
- ATR floor: 0.8% to 1.5%. A higher floor means fewer, faster stocks.
- Trend filter: the 70-bar EMA. Try 35 bars (about 5 days) or drop it.
- Volume score: make `rvol(20) > 1.5` a gate instead of a score.

## v2 (2026-11-26): re-concept for IDX (D-076)
- 2026-11-26 · v2 · the trigger is kept; around it: breadth gate (over 50%, session before), at least 3 of 6 strong-stock checks, 3 ATR stop, no target, exit on a close under the 70-bar EMA. Why: [[2026-11-26 Why known setups fail on IDX]]
  (the market's breadth decides whether a long entry pays; tight stops and fixed targets sell IDX's few large winners).
- v1 archived (Tester archive, restorable). All IDX (838 stocks), intraday, junk filter on, OOS = last 30% of each stock.

| Version | Job | OOS trades | Win % | Exp R (OOS / IS) | PF | Pooled DD | Pooled return | MC median | Demo account | 2x costs R | Gates | Grade |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| v1 | `7ed7a202a54b` | 8561 | 27.7 | -0.461 / -0.394 | 0.50 | 100.0% | -100.0% | -100.0% | -64.6% | -0.714 | 1/6 | F |
| v2 | `1fc8f7dd81ea` | 746 | 35.7 | -0.086 / 0.082 | 0.83 | 60.7% | -50.7% | -51.2% | -1.7% | -0.046 | 1/6 | F |

What we learned (v2):
- Demo account -64.6% → -1.7% (drawdown 64.8% → 10.2%); out-of-sample expectancy -0.461R → -0.086R on 8561 → 746 trades; grade F → F.
- Failed gates now: min_profit_factor, max_drawdown_pct, min_expectancy_r, min_oos_to_is_ratio, must_survive_2x_costs. By entry year: 2026 -0.09R (746).
- Still F: positive in-sample with the new design, at or below zero in the April to November 2026 test window, which had more than half of stocks above their 200-day average on 2% of sessions. The losses are far smaller than v1's; it is not an edge.
- Held for days, not hours: after one session no hourly signal on IDX clears the 0.6% round trip.
- Candidate only: the design was chosen with out-of-sample results in view (see the research note). No forward test yet. Tick size not modelled.

## v3 (2026-11-26): round 3 (D-079)
- 2026-11-26 · v3 · three entry filters shared by all seven hourly strategies: `breadth(20) < 0.65` (not a late-rally entry), ATR rank under 75 (calm volatility), last session's volume under 2x the 20-session average (no volume climax). Entry rules and confluences otherwise as v2. Evidence and the conditions that did
  not hold: [[2026-11-26 Why known setups fail on IDX]], section "Round 3".
- v3 replaces v2 (v2 in the Tester archive). All IDX (838 stocks), intraday, junk filter on, OOS = last 30% of each stock.

| Version | Job | OOS trades | Win % | Exp R (OOS / IS) | PF | Pooled DD | Pooled return | MC median | Demo account | Demo DD | 2x costs R | Stocks positive | Gates | Grade |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| v2 | `1fc8f7dd81ea` | 746 | 35.7 | -0.086 / 0.082 | 0.83 | 60.7% | -50.7% | -51.2% | -1.7% | 10.2% | -0.046 | 33.2% | 1/6 | F |
| v3 | `e0ae8a513fc6` | 205 | 40.0 | 0.162 / 0.224 | 1.38 | 18.5% | +36.8% | +36.1% | +7.9% | 10.5% | 0.111 | 46.4% | 6/6 | C |

What we learned (v3):
- Demo account -1.7% → +7.9% (drawdown 10.2% → 10.5%); out-of-sample expectancy -0.086R → 0.162R on 746 → 205 trades; win rate 35.7% → 40.0%; grade F → C.
- Failed gates: none. Stocks with a positive result: 46.4% (the cap at C lifts at 50% with a positive median stock).
- Candidate only: found in-sample by a research agent, looked at out of sample at most twice, then run once as an official batch. No forward test yet.

## Concepts used (linked 2026-12-05)
From the rules' DSL calls, joined to the concept library (`config/concepts.yaml`, `python -m lemma concepts`).
- `strategies/idx-intraday-vwap-reclaim-v3.yaml`: [[Time-Series Momentum]] · [[Volatility Estimators]] · [[Market Breadth]]

## Round 13 (2026-12-11): replay on bars it was never tuned on (D-186)
`strategies/idx-intraday-vwap-reclaim-v3.yaml`, unchanged, on IDX hourly bars 2020-04-16 to 2023-01-06 (the app's own hourly
cache starts 2024-12, where this rule was designed), the live scan's top 60 rebuilt for each day, fees plus one tick a
fill: 400 trades, 32.2% wins against a 41.1% break-even, −0.198R a trade, profit factor 0.68, demo account −30.0%, −0.45R at 2× costs; +0.05R in 2020, −0.24R in 2021, −0.55R in 2022. **It fails**
the rule set before the run (mean R above 0, day-clustered 5th percentile above 0, profit factor 1.3 or more, positive
at 2× costs). `avwap('D')` was empty on a zero-volume 09:00 bar until D-186, so the rule could not fire on the 10:00 bar on 88% of live days. A limit 0.5 ATR below the signal filled the worse trades (W2). Status not changed: whether the
hourly strategies stay in the scan is Rassam's call. [[2026-12-11 Strategies round 13]]
