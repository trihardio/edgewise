---
type: strategy
status: backtesting
market: idx
symbols: [IDX:BBCA, IDX:BBRI, IDX:BMRI, IDX:TLKM, IDX:ASII]
timeframe: 1d
yaml: strategies/idx-elliott-wave3-swing.yaml
tags: [strategy, swing, idx, elliott, fibonacci]
source: claude
updated: 2026-11-25
---
# IDX Elliott Wave 3 Swing

Built 2026-11-25 for Rassam to refine (he asked for strategies from Elliott waves, AB=CD and the other learned concepts, with targets of at least 3-5% a trade intraday and 10-15% swing). Concepts: [[Elliott Wave]], [[Fibonacci Retracement]].
Strategy Tester: grouped under IDX stocks. Long only, daily bars, swing target +20%.

## Hypothesis
Wave 1 is the last confirmed up-leg. Wave 2 pulls back 50% to 78.6% of it and holds. Wave 3 starts when price closes
above the wave-1 high. Wave 3 is usually the longest wave, so it carries the biggest target of the new set (+20%).

## Market fit
IDX stocks on the daily chart. A swing needs a move of 10-15% or more, and wave 3 aims for 20%. That is about 15 times
the 1.3% round-trip cost on IDX ([[IDX]]), so costs do not eat the target. Long only because IDX retail cannot short.
It is meant for the whole exchange ("All IDX" in the tester). The five default symbols are only a starting set.

## Rules (signal on bar close, fill at next open)
- Wave 2 test: `highest(in_fib_zone(0.5, 0.786, 5), 15) > 0`. Within the last 15 bars, price traded into the 50% to
  78.6% retracement zone of the last confirmed up-leg (5-bar pivots).
- Wave 3 trigger: `bos_up(5)`. The close breaks the last confirmed 5-bar swing high.
- Trend filter: `sma(close,50) > sma(close,200)`.
- Score only (does not gate, `min_score: 0`): volume above 1.3x the 20-day average.
- Stop: `close - swing_low(5) + 0.2 * atr(14)`, which puts it 0.2 ATR under the last confirmed 5-bar swing low (the
  wave-2 low).
- Target: +20%. Time stop: 60 sessions. Long only.
- Risk: 1% of equity per trade, position capped at 20% (`config/risk.yaml`).
- Costs: market (fees, slippage, IDX lot of 100 shares).
- Swings are confirmed pivots, so no lookahead. A swing is known 5 bars after it forms.

## Evidence
- [[Elliott Wave]]: no published test shows wave counts predict returns. The vault uses waves to name structure, not as
  a signal. The concept note adds that most Elliott indicators repaint, and that the last pivot is only confirmed after
  price reverses.
- This strategy does not count five waves. It tests two things only: a 50-78.6% pullback, then a break of the last swing
  high.
- [[Fibonacci Retracement]] measured on BTC 4h (2019 to 2026): pullbacks did not stop at 0.618 more often than at nearby
  ratios. 0.5 and 0.786 sat slightly above their neighbours, within noise. The vault reads fib zones as the middle of
  where pullbacks usually end, not as magnets. Any edge has to come from the trigger and a backtest.
- Not measured on IDX stocks.

## Status
Not backtested yet. Run it in the Strategy Tester: IDX stocks tab, All IDX, Swing.

**2026-11-25 update: backtesting.** v2 (`strategies/idx-elliott-wave3-swing-v2.yaml`) is the candidate. It passes 2 of
the 3 pooled gates and misses profit factor by 0.02 (1.28 vs 1.30). v1 fails 2 of 3.

## Changelog
- 2026-11-25 · v2 · one change: a maximum stop distance, `stop_pct < 10` (stop = wave-2 low minus 0.2 ATR, as % of price).
  Why: in the v1 All-IDX batch (job `aefad6cf1033`), stop-outs averaged -16.6% (gaps -23.0%) against the +20% target.
  Winners paid only +1.27R, under `config/risk.yaml → min_reward_risk` 2.0. With stops under 10%, +20% is at least 2R.
- 2026-11-25 · v3 · one change: the 200-day average must be rising, `rising(ma200, 20)`. Tested with the junk filter OFF
  (`filter=none`, as Rassam asked). Why: re-run with the filter off, v2 (job `eafa2ef72360`) passed 5 of 6 gates and failed
  only drawdown (36.4% vs 25%). Its edge sat in 2025 (+0.52R). 2024 (-0.01R) and 2026 (-0.03R) were flat, at a 28-29% win rate.
  Result (job `6aad4a2b0b1f`): expectancy +0.21R → +0.27R, PF 1.31 → 1.40, 2024 -0.01R → +0.17R. Drawdown is still 35.4% (fail).
  Grade C (61.2) vs v2 C (51.7). It is a candidate: it was picked after seeing v2's out-of-sample report.

## Results (All IDX, swing, 1d, from 2018-01-01, OOS = last 30% of each stock)
| Version | Job | OOS trades | Win % | Exp R (OOS / IS) | PF (OOS) | Avg trade % net | Pooled OOS DD | Gates (pooled) |
|---|---|---|---|---|---|---|---|---|
| v1 | `aefad6cf1033` | 1769 | 49.5 | 0.11 / 0.123 | 1.23 | 1.12 | -89.3% | 1/3 |
| v2 | `191702df7402` | 471 | 35.2 | 0.191 / 0.137 | 1.28 | 1.13 | -38.5% | 2/3 |
| v2, filter off | `eafa2ef72360` | 468 | 35.5 | 0.213 (OOS/IS 1.01) | 1.31 | 1.14 | -36.4% | 5/6 |
| v3, filter off | `6aad4a2b0b1f` | 379 | 36.1 | 0.270 (OOS/IS 1.05) | 1.40 | 1.20 | -35.4% | 5/6 |

## What we learned
- v1's weakness was the payoff, not the entry. The wave-2 low is often 15%+ below the breakout, so a fixed +20% target
  is roughly 1.2R. Capping the stop at 10% raised OOS expectancy from 0.11R to 0.19R and cut the pooled drawdown
  from -89% to -39%.
- In v2, a 2R target would be worse. Only 25 non-target trades ever reached +2R, while the 119 target hits averaged +3.1R.
- Tightening the cap from 10% toward 8% isn't supported. The 8-10% band (about 100 stop-outs against about 60 target hits)
  earns about the same expectancy as tighter stops.
- The edge is concentrated in 2025 (+0.52R). In 2024 (-0.08R) and 2026 (-0.01R) it was flat. It also leans on
  illiquid names: stocks trading ≥ 5 bn a day show -0.01R over 102 trades, and stocks priced under 200 show +0.67R over
  89 trades. Treat both as regime and fill-realism risks.
- The DSL cannot read another symbol, so an IHSG regime filter can't be written yet. A break-even or trailing stop
  also isn't expressible.
- v3 (2026-11-25): a rising 200-day removed the weakest 2024 trades (+0.17R now). It did not fix the drawdown.
  That comes from a 28-trade losing streak: many stocks stop out together in a market-wide drop, which a per-stock filter cannot see.
- With the junk filter off, the edge is in illiquid names. Stocks trading ≥ 5 bn a day: +0.03R over 89 trades (v3).
  Stocks trading < 1 bn a day carry most of the pooled result. Fills at the backtest's 10 bps slippage are unlikely there.
- Rejected for v4, with evidence from v3's trades. A +15% target: only 9 of 222 stop-outs reached +2R first, while 97
  target hits would each lose about 5%. A minimum stop distance: in v2, 29 stop-outs on stops under ~4% cost about 36R,
  but 10 target hits on tight stops paid about 81R.

## Ideas to refine
Change one thing at a time.
- Target: try +15% against +20%. A lower target banks more winners inside 60 sessions.
- Pivot size `n` in `in_fib_zone` and `bos_up` (5 now). A larger `n` gives fewer, cleaner legs.
- Pullback zone: 0.5-0.786 now. Try the narrower 0.618-0.786.
- Volume score: make `rvol(20) > 1.3` a gate instead of a score.

## v4 tried and not kept (2026-11-26, D-072)
One change from Elliott's own guideline that wave 3 is the strongest wave: the breakout bar's range must be more than
1.2x the 14-bar average (`range_norm(14) > 1.2`). LQ45, daily, costs in:

| Version | In-sample trades | In-sample expectancy | Out-of-sample trades | Out-of-sample expectancy | Stocks positive |
|---|---|---|---|---|---|
| v3 | 75 | −0.04R | 31 | −0.16R | 5 of 18 |
| v4 | 51 | +0.31R | 19 | −0.34R | 4 of 14 |

v4 looked better in-sample and was worse out of sample: the in-sample gain was noise on 51 trades. Rejected
(`strategies/idx-elliott-wave3-swing-v4.yaml`, status rejected). On LQ45 neither version has an edge; v3's C grade
comes from the All IDX run, carried by a few stocks.
