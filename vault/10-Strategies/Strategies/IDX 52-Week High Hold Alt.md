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
