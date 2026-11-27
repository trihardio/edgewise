---
type: backtest
strategy: "all 15 strategies/idx-*.yaml"
symbols: [IDX All IDX]
timeframe: 1d and 1h
period: daily 2018-01-01 → 2026-11-25, hourly 2024-12-06 → 2026-11-25
engine: native (batch code path, junk filter on)
verdict: 1 of 12 failing strategies improved to C (Calm Uptrend v2); 11 stay F; 3 C strategies left unchanged
tags: [backtest, idx, batch, confluence, refit]
source: claude
updated: 2026-11-26
---
# IDX strategy refit: a 3-confluence floor on every IDX strategy (2026-11-26)

> [!note] Superseded the same day
> A floor alone could not fix the failing strategies. The re-concept that followed (market breadth filter, wide stop,
> trend exit) moved three more to C and two to D: [[2026-11-26 Why known setups fail on IDX]] and D-076.

Rassam asked (2026-11-26, before sleeping): backtest every IDX strategy graded F or ungraded, improve each to grade C
or better from its backtest history, raise the win rate without lowering the return or the Monte Carlo median, drop
trades with only 1-2 confluences matched, junk filter on, swing strategies in swing mode and intraday ones in intraday
mode. Strategies already at C: change little, add the floor only if the total return and the Monte Carlo median do not fall.

**Result in one line:** the floor lifted [[IDX Calm Uptrend]] from D to C (v2, official batch `45f6ed64038e`). A v6 of
[[IDX Elliott Wave 3 Swing]] was written, run (`26788bdf75b9`) and not kept. The other 10 failing strategies have no
version that holds out of sample. 11 stay F. No grade was forced.

## Method
- Universe: All IDX (838 stocks), junk filter on (`filter=clean`), reviewed pumps skipped. Same code path as
  `make batch` (`batch.stock_spec`, `pumps.filter_rules`, `service.run_backtest`), run from a scratch harness on bars
  downloaded once on 2026-11-26. The harness reproduced the saved batches (Alt v2: 244 OOS trades at +0.58R against
  246 at +0.57R in job `bc2a3f752b42`).
- Out-of-sample = the last 30% of each stock's bars (daily: about mid-2024 on; hourly: about April 2026 on).
- Each trade was tagged with about 27 causal features read on the signal bar (the bar before the fill).
- Confluences were chosen from **in-sample trades only** (expectancy by feature tercile, thresholds = rounded tercile
  cuts). A candidate was then looked at out of sample once. Out-of-sample looks per strategy are counted below.
- "Return" is the pooled 1%-risk path of the out-of-sample trades; "MC median" is the median final return of
  `montecarlo.visual` (2,000 runs, seed 11) on the same trades. Both are what the Tester shows for a batch.

## Shared confluence sets (found in-sample, the same pattern in every strategy of the kind)
Swing (daily), at least 3 of 5:
`ma200 > 1.035 * prev(ma200, 20)` · `close > 1.2 * ma200` · `roc(close, 120) > 30` · `range_norm(14) > 1.4` · `rvol(20) > 1.3`

Intraday (hourly), at least 3 of 6:
`roc(close, 35) > 7.5` · close 6% above `ema(close, 70)` · close 11% above `ema(close, 350)` · `ema70` up 2% in 35 bars ·
`efficiency(close, 35) > 0.25` · value traded above Rp 12 bn a day

## Swing strategies (All IDX, 1d)
Baseline = the strategy as it was. "Floor" = the same trades with fewer than 3 checks matched removed.

| Strategy | Grade before | Baseline OOS: trades, win %, exp R, return, MC median | With the floor, OOS | Outcome |
|---|---|---|---|---|
| 52-Week High Hold Alt v2 | C | 244 · 32.0% · +0.58R | already 3 of 3 checks | unchanged |
| 52-Week High Hold v6 | C | 352 · 32.4% · +0.49R · +370% · +362% | 241 · 33.2% · +0.61R · +273% · +260% | unchanged: return and MC median fall |
| 52-Week High Hold v4 | C | 421 · 31.8% · +0.42R · +367% · +354% | 308 · 32.5% · +0.49R · +277% · +267% | unchanged: return and MC median fall |
| Calm Uptrend | D | 716 · 19.3% · +0.13R · +117% · +116% | own 6 checks: 281 · 19.6% · +0.20R · +62% · +57% (official run: 291 · 19.2% · +0.17R · +52% · +50%) | **v2 kept, grade C** |
| Elliott Wave 3 Swing v5 | F | 187 · 33.2% · +0.11R · +17% · +15% | shared 5: 52 · 28.8% · +0.25R · +11% · +10% (official run: 51 · 23.5% · +0.10R · +3% · +1%) | v6 not kept, stays F |
| Elliott ABC Pullback | F | 321 · 43.9% · -0.15R · -39% | shared 5: 91 · 49.5% · -0.10R · -9%; own 5 (4 of 5): 91 · 47.3% · -0.11R | stays F |
| Harmonic PRZ Swing | F | 192 · 37.5% · -0.16R · -28% | own 5: 66 · 45.5% · +0.06R · +4%; shared 5: 66 · 43.9% · -0.04R | stays F |

- **52-Week High Hold v4 and v6:** the floor raises expectancy and cuts the drawdown (v4 26.1% → 18.3%, which would pass
  the drawdown gate it fails now), but the removed trades were still positive (+0.24R each on v6), so the total falls.
  Rassam's rule for C strategies is "do not lower the total", so both files are untouched. v6 plus a 3-check floor
  already exists as Alt v2.
- **Elliott Wave 3:** a first set picked from its own in-sample trades (20-day gain, efficiency, RSI, bar size,
  volume) made +0.26R in-sample and +0.04R out of sample: overfit, dropped. The shared set looked fine as a filter on
  v5's trades (+0.25R) and failed as a real run (v6: +0.10R, win rate 23.5%, pooled return +2.8% against v5's +21.0%).
- **Calm Uptrend v2:** grade C, 5 of 6 gates (fails OOS/IS 0.45). Pooled return and MC median fall (+117% → +52%,
  +111% → +50%); the demo account rises (+21.4% → +39.0%, drawdown 8.6% both). Win rate unchanged at 19%.
- **Elliott ABC, Harmonic PRZ:** in-sample both entries net about zero before any filter (-0.09R and -0.03R). The
  floor lifts the in-sample figure and the out-of-sample figure stays at or below zero in 3 of 4 tries. A trailing
  exit instead of the +15% target (the 52-Week family's exit) was tested in-sample only and did not help (ABC -0.03R,
  Harmonic +0.01R, Wave 3 +0.04R): a pullback entry is under the trailing line from the first bar. Both are dip-buying
  entries; on IDX daily bars only the breakout and trend entries hold out of sample.

Out-of-sample looks: Calm Uptrend 3 (two estimates, one real run), Wave 3 3 (two estimates, one real run), ABC 2,
Harmonic 2, 52-Week v4 and v6 1 each.

## Intraday strategies (All IDX, 1h, 15-day cap)
| Strategy | Baseline in-sample: trades, win %, exp R | Baseline OOS: trades, win %, exp R | Shared floor, in-sample | Outcome |
|---|---|---|---|---|
| Opening Range Break | 6,214 · 39.7% · -0.06R | 2,461 · 37.4% · -0.17R | 2,227 · 41.7% · +0.07R | stays F (see below) |
| Gap-Down Reversal | 507 · 42.4% · -0.00R | 329 · 36.5% · -0.15R | 227 · 40.5% · +0.02R | stays F |
| Prior-Day High Break | 4,015 · 41.6% · -0.16R | 1,800 · 42.2% · -0.19R | 1,582 · 48.7% · -0.05R | stays F |
| Squeeze Release | 3,960 · 34.8% · -0.16R | 1,543 · 34.2% · -0.22R | 1,079 · 35.8% · -0.03R | stays F |
| RSI-2 Snapback | 10,941 · 44.5% · -0.12R | 4,041 · 41.6% · -0.16R | 2,813 · 48.7% · -0.08R | stays F |
| Sweep Reclaim | 5,758 · 30.0% · -0.33R | 2,329 · 31.3% · -0.30R | 1,824 · 32.1% · -0.21R | stays F |
| ABCD Reversal | 2,319 · 29.7% · -0.38R | 1,213 · 25.5% · -0.52R | 157 · 40.1% · -0.13R | stays F |
| VWAP Reclaim | 20,546 · 29.3% · -0.39R | 8,469 · 27.5% · -0.47R | 7,574 · 28.6% · -0.39R | stays F |

- Seven of the eight lose **in-sample** in every feature tercile and at every confluence count. With no in-sample edge
  there is nothing honest to carry forward, so no out-of-sample look was spent on them.
- **Opening Range Break** was the only one with a positive in-sample subset. Two candidates, each looked at once:
  no 12-bar time stop + the shared floor: in-sample +0.11R → OOS **-0.13R** (635 trades);
  no time stop, no target, exit on a close under the 35-bar EMA + the shared floor: in-sample +0.20R → OOS **-0.13R**
  (556 trades, win rate 29%). Hourly momentum that paid from December 2024 to April 2026 did not pay after.
- Cost is the common cause. Stop-outs average -1.16R to -1.25R and gap stops about -2R on stops of 2-5% of price: an
  IDX round trip (0.40% fees + 2 × 10 bps slippage) is about 0.2R a trade. A 40% win rate at 2R gross pays +0.20R
  before costs and about 0.0R after.
- This agrees with [[2026-11-24 IDX Brief day-by-day]] and D-072 (six intraday strategies, all rejected).

## What we learned
- On IDX daily bars, trend strength is what separates winners: a fast-rising 200-day average, price far above it, a
  large 120-day gain, a big signal bar, high volume. It shows in-sample in all six swing strategies and held out of
  sample for the three breakout/trend entries (52-Week High, Calm Uptrend, Wave 3). It did not rescue the two
  dip-buying entries.
- A confluence floor raises expectancy and cuts drawdown, and it lowers the total return whenever the removed trades
  were still positive. Higher win rate **and** an unchanged total are only possible when the removed trades lose.
- The win rate barely moves with the floor on trend strategies (19% → 20% on Calm Uptrend, 32% → 33% on 52-Week): their
  profit is in the size of the winners, not in how often they win.
- Confluences picked from one strategy's few hundred in-sample trades overfit (Wave 3: +0.26R → +0.04R).
- A floor estimated by filtering old trades is only a screen. The real run differs: a skipped weak signal frees the
  strategy to take a later one. Calm Uptrend matched (est. +0.20R, real +0.17R); Wave 3 did not (est. +0.25R, real
  +0.10R). The floor figures for 52-Week v4 and v6 above are estimates of this kind.

## Not tested
- Tick size is still not modelled, so every figure leans optimistic.
- No forward test. A C grade ranks a strategy; it is not proof of an edge.
- An LQ45-only run of Calm Uptrend v2.
- The 10 strategies left at F were not redesigned from scratch: a new entry idea is a new strategy, not a refit.
