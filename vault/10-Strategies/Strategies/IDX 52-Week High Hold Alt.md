---
type: strategy
status: backtesting
market: idx
symbols: [IDX:BBCA, IDX:BBRI, IDX:BMRI, IDX:TLKM, IDX:ASII]
timeframe: 1d
code: strategies/idx-52w-high-hold-alt-v2.yaml
tags: [strategy, momentum, idx]
source: claude
updated: 2026-11-26
---
# IDX 52-Week High Hold Alt

Branch of [[IDX 52-Week High Hold]] v6, built 2026-11-26 from the Strategy Tester's Build panel (Save: new strategy).
Rassam asked for a win rate of at least 55% and to skip trades that do not follow most or all of the plan.

## Hypothesis
Same as v6: traders anchor on the one-year high, so the first close through it after a 20-session base keeps running
(George and Hwang 2004). Added idea: a breakout that fails at once has weak demand behind it. That shows on the breakout
day as low volume, a close in the lower half of the day's range, or a flat 50-day average. Skipping those should remove
the failed breakouts.

## Rules (signal on bar close, fill at next open)
- v6 entry, unchanged: close > `prev(highest(close,250),1)`, that high flat for 20 sessions, `ma50 > ma200`,
  `pct_rank(atr_pct,250) < 67`, `atr_pct <= 6`.
- New gate: at least 2 of 3 must hold (`min_score: 2`): `rvol(20) > 1.2` (relative volume; no concept note yet); close in the top half
  of the day's range; `ma50 > prev(ma50,20)`.
- Stop: 3 ATR(14). Exits: close below `highest(close,22) - 3*atr(22)` or below the 100-day average; 60-session cap.
- No tunable params. Aimed for: win rate ≥ 55% with v6's R:R (no fixed target, average winner about +38%).

## Result (All IDX, swing, daily from 2018, out-of-sample = last 30% of each stock, measured 2026-11-26)

| Version | OOS trades | Win % | Exp R | PF | Drawdown | Avg winner | Gates | Job |
|---|---|---|---|---|---|---|---|---|
| v6 (re-run) | 354 | 32.2 | +0.49 | 1.78 | 22.6% | +37.8% | 6/6 | b656c0efbe8d |
| Alt | 341 | 32.0 | +0.50 | 1.80 | 21.8% | +38.6% | 6/6 | 8afc7397754f |

Report: [[2026-11-25 IDX 52-Week High Hold Alt IDX All IDX swing]].

## Why rejected
- The gate removed 13 of 354 trades. Almost every v6 breakout already passed 2 of the 3 checks. That makes it the same
  strategy as v6, not a new one.
- Trades held 1-5 sessions: still 79 trades at 1.3% win rate. Trades held 6-20 sessions: 123 trades at 15.4%. The
  failed breakouts look the same on the breakout day as the good ones.

## Changelog
- 2026-11-26 **v2** (`strategies/idx-52w-high-hold-alt-v2.yaml`, Save: replace, Rassam asked for 3-4 checks matched):
  all 3 breakout checks must hold (`min_score` 2 → 3). Old Alt re-run job 6f3182ff9d87 (same numbers as 8afc7397754f),
  v2 job bc2a3f752b42. Old file archived to `data/cache/strategy-trash/idx-52w-high-hold-alt-20261126-042848.yaml`.

| Version | OOS trades | Win % | Exp R | PF | Drawdown | Avg winner | 2x costs R | Demo account | Gates | Job |
|---|---|---|---|---|---|---|---|---|---|---|
| Alt (re-run) | 341 | 32.0 | +0.50 | 1.80 | 21.8% | +38.6% | +0.30 | +106.8% | 6/6 | 6f3182ff9d87 |
| Alt v2 | 246 | 31.7 | +0.57 | 1.89 | 20.0% | +42.9% | +0.35 | +42.1% | 6/6 | bc2a3f752b42 |

- v2 did not cut failed breakouts. Trades closed in 1-5 sessions were 23.2% of trades (79 of 341), now 26.4% (65 of 246),
  win rate 1.3% → 1.5%. The extra check removed 95 trades in about the same mix of winners and losers.
- 2026 entries got worse: 116 trades at -0.19R → 84 at -0.42R. The +0.07R gain overall comes from 2025 (+1.23R → +1.57R).
- Status: candidate, chosen after a fourth All IDX OOS look this round. Treat the +0.07R gain as noise.

## What we learned
- Requiring all 3 breakout-day checks (v2) did not separate the failures either. Next lever is exit management, which the DSL
  cannot express yet (break-even or partial exit after +1R: 67 of ~240 losers were +1R first).
- Volume, close location and a rising 50-day do not separate v6's failed breakouts from the ones that ran.
- v6's 32% win rate is built into its exits: no target, a wide trail, and winners averaging +38%. The one version that
  reached 54.5% was v2 (+15% target). It fell to +0.21R, then to about +0.05R once IDX tick size was counted.
- A 55% win rate on this idea means a fixed target. That trades away the fat-tail winners that carry it. Third
  All IDX OOS look in this round, so selection bias applies.

## v3 (2026-11-26): round 3 (D-079)
- 2026-11-26 · v3 · the trailing exit sits 4 ATR(22) under the 22-session high close (was 3). Entry rules and confluences otherwise as v2. Evidence and the conditions that did
  not hold: [[2026-11-26 Why known setups fail on IDX]], section "Round 3".
- v3 replaces v2 (v2 in the Tester archive). All IDX (838 stocks), swing, junk filter on, OOS = last 30% of each stock.

| Version | Job | OOS trades | Win % | Exp R (OOS / IS) | PF | Pooled DD | Pooled return | MC median | Demo account | Demo DD | 2x costs R | Stocks positive | Gates | Grade |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| v2 | `bc2a3f752b42` | 246 | 31.7 | 0.570 / 0.354 | 1.89 | 20.0% | +244.6% | +230.3% | +42.1% | 10.5% | 0.351 | 37.1% | 6/6 | C |
| v3 | `a368c8ae81b1` | 242 | 31.8 | 0.630 / 0.598 | 1.91 | 19.0% | +295.6% | +285.1% | +46.3% | 15.2% | 0.519 | 36.7% | 6/6 | C |

What we learned (v3):
- Demo account +42.1% → +46.3% (drawdown 10.5% → 15.2%); out-of-sample expectancy 0.570R → 0.630R on 246 → 242 trades; win rate 31.7% → 31.8%; grade C → C.
- Failed gates: none. Stocks with a positive result: 36.7% (the cap at C lifts at 50% with a positive median stock).
- Candidate only: found in-sample by a research agent, looked at out of sample at most twice, then run once as an official batch. No forward test yet.

## Round 6: long window and a clean holdout (2026-11-28)
Source: [[2026-11-28 IDX strategies round 6, long window]]. Alt v3 unchanged on the 2009-2017 holdout: 476 trades, +0.25R, PF 1.44, win 38.2%, demo
+29.5% (DD 14.6%); 2015-2017 alone +0.16R, PF 1.30. Holdout batch C, whole-window batch A (82.8). It holds up, but below
52-Week v8 on every window, and it is the same family.

Not kept: no 60-session cap (design demo +183% → +135%). The sector gate (top 3 of 11 IDX-IC sectors by 126-session return)
raised the design demo to +512% but kept 31% of the trades, so the pre-declared trade rule rejected it before any holdout
look; it is an open question for Rassam.

## Alt v4: a buy stop above the signal bar's high (2026-12-05, round 8)
`strategies/idx-52w-high-hold-alt-v4.yaml` = Alt v3 with one change: a buy stop one tick above the signal bar's high,
live for 2 sessions, instead of the next open. Evidence: [[2026-12-05 Strategies round 8, new sources and
structure]], section 5.
- **Design (2018-2026):** account +378% against +152%, drawdown 14.3% against 17.4%, 483 trades against 662, win
  rate 36.4% against 34.1%, +0.980R against +0.799R. It keeps its pass with one extra tick on every fill (+337%).
- **Holdout, one look, 2015-2017:** account +23.5% against +14.4%, win rate 45.3% against 36.0%, +0.321R against
  +0.159R, 86 trades against 125, drawdown 7.2% against 7.9%.
- **Official batch, 2009-2026** (job `c8c83c5493ce`): 257 out-of-sample trades, +0.666R, PF 2.03, win rate 32.7%,
  6 of 6 gates, demo +154.9% with a 9.4% drawdown (Alt v3: +96.0%, 17.7%, and it hit the 15% halt), app grade
  A (87.0) against A (82.8).
- **Context:** two other rules tripled Alt v3 on 2018-2026 and failed 2015-2017 (the confirmed-trades rule, D-162,
  and the sector gate, round 8 section 1). This one held on the unseen years.
- **Status:** `backtesting`.

### Live since 2026-12-05 (D-165): Alt v4 takes the forward test

- Rassam: "wire it". Alt v4 is `forward-testing`; Alt v3 is `retired` as superseded (not a failure).
- An Alt v4 setup is a paper stop order one tick above the signal bar's high, live for 2 trading days, then dropped
  unfilled. Details and limits: [[Decision Log]] D-165.

## Round 12 (2026-12-10): no rule change
Measured in [[2026-12-10 IDX strategies round 12]] (tables: [[2026-12-10 IDX round 12 meta-labeling, exits and new families]]).
- **Managed exits** (entries 2018-2026, beside the plain version): none kept. A third off at +1R with break-even raises
  the win rate from 36.5% to 53.2% (break-even 34.5%) but cuts the trade from +0.984R to +0.558R and
  the demo account from 381.4% to 171.32%. A 20-session soft time stop: 47.3% wins, +0.469R, demo 251.17%.
- **One IDX tick of slippage a side** instead of 10 bps (median tick 48.5 bps of price), entries 2018-2026:
  +0.982R becomes +0.894R, win 36.4% becomes 36.0%, demo 381.4% becomes
  300.3%; whole-window gates still pass with ticks. Only stocks the live scan lists (Rp 1 bn a day):
  406 trades, +0.766R with ticks.
- **Meta-model filter** (walk-forward 2013-2026, failed overall): here +0.785R on 651 trades against
  +0.817R on the 460 it would take; demo 440.35% against 525.57%. Not wired.
- **Entries in 2026** (closed by 2026-11-27): 58 trades, 15.5% wins, -0.604R a trade.

## Concepts used (linked 2026-12-05)
From the rules' DSL calls, joined to the concept library (`config/concepts.yaml`, `python -m edgewise concepts`).
- `strategies/idx-52w-high-hold-alt-v3.yaml`: [[Time-Series Momentum]] · [[High-Volume Return Premium]] · [[Volatility Estimators]] · [[52-Week High Anchoring]]
- `strategies/idx-52w-high-hold-alt-v4.yaml`: [[Time-Series Momentum]] · [[High-Volume Return Premium]] · [[Volatility Estimators]] · [[52-Week High Anchoring]]
