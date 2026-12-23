---
type: strategy
status: backtesting
market: idx
symbols: [IDX:BBCA, IDX:BBRI, IDX:BMRI, IDX:TLKM, IDX:ASII]
timeframe: 1d
yaml: strategies/idx-recovery-leaders.yaml
tags: [strategy, swing, idx, regime, breakout, paper-route]
source: claude
updated: 2026-12-13
---
# IDX Recovery Leaders

Built 2026-12-13 in round 14.5 (workstream A, [[2026-12-13 Strategies rounds 14 and 14.5]], D-190). On paper as an
**unpassed forward test** (paper route, D-188): every signal at 0.25% risk, outside the picker, stopped at −5R total or
after 30 closed trades averaging below 0R, promotion flagged at 30+ trades averaging +0.15R or better.

## Hypothesis
When the IHSG bear regime ends, the stocks that reach a new one-year closing high first are the ones institutions buy
into the recovery. Buy them in the 40 sessions after the label leaves bear, and hold while they stay above their
50-day average. A [[Time-Series Momentum]] and [[52-Week High Anchoring]] entry timed by the market regime ([[IDX 52-Week High Hold]] is the same
breakout without the regime window).

## Rules
- IHSG regime (`regime("idx")`, D-188: bull = close > SMA200 and SMA50 > SMA200, bear = both below) is not bear today,
  and was bear within the stock's last 40 daily bars.
- The close is above yesterday's 250-session closing high and above the 50-day average.
- Exit: 3 ATR(14) stop, a close under the 50-day average, or 60 sessions.
- Universe and filters: the live IDX scan's (Rp 5 bn traded-value floor, the batch clean filter), as tested.

## Evidence (scripts/research/round14_5/a_idx/report.md; engine trades, IDX costs with 1 tick of slippage)
| Window | Trades | Mean R (1x / 2x) | PF | Win (break-even) | Controls: same window random / same day other stock |
|---|---|---|---|---|---|
| Design 2002-2017 | 99 | +0.668 / +0.501 | 2.57 | 48.5% (26.8%) | +0.329 / +0.124 |
| Validation 2018-2026 | 353 | +0.917 / +0.748 | 2.81 | 40.8% (19.7%) | +0.624 / +0.213 |

By recovery: after 2018 +0.681R (31), after 2019-20 +0.737R (91), after 2022-23 +0.494R (139), after 2025 H1
+1.813R (92). Mean net +12.2% a trade in validation; 35.4% of trades reach +3% net.

## Against it
- Random entries in the same 40-session window earn +0.62R: the window carries most of the edge, the stock choice adds
  about +0.3R.
- Without 2025 it is +0.521R; without the best 10 days +0.326R; without the best 5% of stocks +0.286R; median trade
  −0.39R. A few small-cap runs (IMPC, JARR, BUVA in 2025) make the mean.
- Inside the demo account with `config/risk.yaml` limits it adds nothing at 0.25% (signals cluster and crowd out the
  other rules); the paper bot skips portfolio limits (D-108), so the forward test measures it alone.
- Win rate 40.8% is below the 60% target; no planned reward:risk (rule exits). 26 versions were tried in the workstream.
- `lowest(regime("idx"), 40)` counts the stock's own bars, not IHSG sessions; for a stock with missing days it looks
  further back.
- It cannot fire while IHSG is labelled bear, as it is on 2026-12-13.

## Grade
C since 2026-12-23 (batch 94c6ad10673c, All IDX, junk filter): 323 out-of-sample trades, +1.68R, profit factor 4.29, 5 of 6 gates. It fails on a
51.6% worst fall against the 25% limit. Every trade comes from two market recoveries (July to October 2024, May to September 2025), so it is two
events, not 323 independent trades.
