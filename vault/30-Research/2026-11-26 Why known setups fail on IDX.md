---
type: research
status: draft
market: idx
tags: [research, idx, regime, breadth, strategy-design, grades]
source: claude
updated: 2026-11-26
---
# Why known setups fail on IDX, and what pays instead (2026-11-26)

Rassam asked: 11 of 15 IDX strategies grade F. These are known methods (Elliott, harmonic, opening-range break, VWAP,
RSI-2, liquidity sweeps). Why do they not perform, is the ranking wrong, and does IHSG behave differently from NQ or
BTC? Refine and re-concept them for a real edge on IDX.

## Verdict
- **The entry pattern is not where the edge is on IDX.** Whether the broad market is taking part decides if a long
  entry pays. The same pattern makes money with more than half of IDX stocks above their 50-day average and loses
  with fewer than 40%, in sample and out of sample.
- **The old strategies were built like BTC and NQ strategies:** tight stops, fixed small targets, short holds. On IDX
  that design pays the costs many times and sells the few large winners that carry the whole result.
- **The ranking is mostly right, with one real blind spot:** the hourly strategies are graded on April to November
  2026 only, a falling market, after an in-sample window that was mostly 2025's rise. No long-only hourly strategy can
  pass that. Details under "Is the ranking wrong?".

## What was measured
All IDX (838 stocks), junk filter on, reviewed pumps skipped. Daily bars 2018-01-01 to 2026-11-25; hourly bars
2024-12-06 to 2026-11-25 (Yahoo keeps about 720 days). In-sample = the first 70% of each stock's bars; out-of-sample =
the rest. Every figure is net of a 0.6% round trip (0.40% fees + 2 x 10 bps slippage); tick size is not modelled.
Event study: every bar where a signal fired, entry at the next open, return to the close N bars later.

## Finding 1: market breadth decides, the pattern does not
Mean net % after 20 and 60 sessions (daily bars). Breadth = share of IDX stocks above their own 50-day average
([[Market Breadth]]).

In-sample (2018 to mid-2024):

| Signal | All | Breadth > 50% | Breadth < 35% | Strong stock | Strong stock + IHSG rising |
|---|---|---|---|---|---|
| New 250-day high after a base | +3.6 / +10.2 | +7.5 / +15.7 | -1.0 / +2.8 | +7.0 / +19.7 | +9.0 / +23.4 |
| New 60-day high | +2.4 / +4.3 | +5.3 / +6.5 | -0.1 / -0.8 | +5.8 / +10.9 | +6.3 / +11.1 |
| New 20-day high | +1.9 / +3.5 | +5.6 / +7.0 | -0.3 / -0.9 | +4.8 / +10.1 | +5.1 / +9.5 |
| Squeeze breakout | +1.8 / +4.9 | +5.3 / +11.1 | -1.1 / -1.1 | +1.8 / +6.8 | +3.2 / +9.7 |
| Gap up that holds | +0.9 / +7.5 | +5.3 / +15.0 | -3.7 / +2.4 | +10.4 / +24.9 | +9.2 / +26.4 |
| Break of structure | +1.0 / +3.2 | +4.5 / +7.5 | -1.0 / -1.3 | +3.1 / +9.6 | +3.7 / +9.6 |
| Wave-2 pullback then break | +0.9 / +2.9 | +4.6 / +8.1 | -0.7 / +0.4 | +2.9 / +7.2 | +3.8 / +10.1 |
| Close back above the 20-day | +0.5 / +2.7 | +2.6 / +6.1 | -0.5 / +0.5 | +2.2 / +8.4 | +2.7 / +10.7 |
| RSI(2) dip in an uptrend | +0.5 / +2.6 | +1.1 / +5.1 | +1.0 / +0.5 | +1.3 / +4.7 | +0.4 / +4.7 |
| Bullish FVG retest | +0.3 / +2.2 | +3.6 / +5.9 | -1.1 / -0.6 | +1.8 / +6.6 | +2.3 / +8.2 |
| Order-block retest | +0.8 / +1.9 | +2.9 / +5.4 | -0.1 / -0.7 | +2.4 / +4.6 | +3.3 / +8.8 |
| AB=CD bullish | -0.6 / -0.9 | +0.1 / +2.2 | +0.7 / -0.6 | +4.0 / +6.1 | +3.2 / +7.8 |
| Harmonic bullish zone | -0.9 / -0.3 | +2.1 / +3.4 | -1.3 / -1.3 | +1.0 / +1.7 | +4.3 / +8.6 |
| Sweep of a swing low, reclaimed | -1.3 / -0.2 | -0.0 / +3.0 | -1.7 / -1.0 | +1.0 / +3.9 | +2.1 / +6.6 |

"Strong stock" = 120-day gain over 30% and a 200-day average up 3.5% in 20 sessions.

Out-of-sample (mid-2024 to November 2026), one look:

| Signal | All | Breadth > 50% | Breadth < 40% | Strong + breadth > 50% | Strong + breadth < 40% |
|---|---|---|---|---|---|
| New 250-day high after a base | +2.3 / +6.9 | +5.1 / +9.7 | -4.8 / -0.6 | +4.0 / +4.8 | -8.6 / -5.1 |
| New 60-day high | +2.8 / +7.9 | +4.5 / +8.9 | -2.3 / +3.3 | +7.8 / +12.2 | -3.8 / -1.2 |
| New 20-day high | +1.9 / +4.4 | +4.2 / +6.3 | -2.6 / -0.4 | +7.6 / +11.4 | -5.2 / -6.1 |
| Break of structure | +0.3 / +1.0 | +2.3 / +2.2 | -3.1 / -1.9 | +5.5 / +5.1 | -4.2 / -10.9 |
| Order-block retest | -0.7 / +0.7 | +1.5 / +0.3 | -4.1 / -1.7 | +5.9 / +8.3 | -6.4 / -11.2 |
| Close back above the 20-day | -2.1 / +0.3 | +0.5 / +1.6 | -6.3 / -3.8 | +4.8 / +5.7 | -8.3 / -10.9 |
| RSI(2) dip in an uptrend | -0.4 / +1.6 | +2.0 / +5.2 | -3.2 / -4.5 | +2.8 / +3.9 | -4.8 / -7.7 |
| AB=CD bullish | -3.6 / +1.9 | -0.2 / +3.6 | -4.4 / +0.6 | too few | -10.3 / -14.3 |
| Volume-spike up day | -1.1 / -1.4 | +2.6 / +0.5 | -7.5 / -6.0 | +4.2 / -1.7 | -12.6 / -20.0 |

Read it this way: a strong stock is the best thing to own in a broad market and the worst in a narrow one. IHSG above
its own 200-day average helps too, but less than breadth (in-sample, new 60-day high: +3.2 / +5.1 against +0.2 / +2.1).

## Finding 2: a few large winners carry everything
- After **every** daily signal the median 60-session outcome is negative (-2% to -15%), while the mean is positive.
  Win rates are 35% to 47%. The profit sits in a small number of very large moves.
- So a fixed +15% or +20% target sells exactly the trades that pay for the rest, and a tight stop under a swing low
  takes many small losses first. Elliott Wave 3 v5: 156 of 289 in-sample trades stopped at -1.08R. Elliott ABC: wins
  +1.18R, losses -1.05R, 43% win rate, which cannot be positive.
- The strategies that already graded C (the 52-Week High family) use a 3 ATR stop, no target and a trend exit.
- A higher win rate is not available on IDX trend entries. The floor moved Calm Uptrend from 19.3% to 19.2%.

## Finding 3: a short hold cannot beat the costs
Hourly bars, mean net % after 1, 5 and 15 sessions, in-sample:

| Signal | All | Breadth > 50% | Breadth < 40% | Strong stock + breadth > 50% |
|---|---|---|---|---|
| Opening-range break | -0.0 / +0.8 / +1.6 | +0.2 / +1.2 / +3.9 | -0.3 / +0.3 / -1.5 | +0.4 / +2.0 / +6.3 |
| Prior-day high break | -0.5 / +0.3 / +1.2 | -0.4 / +0.4 / +2.9 | -0.6 / +0.2 / -1.2 | -0.2 / +1.5 / +5.2 |
| VWAP reclaim | -0.7 / -0.3 / +0.5 | -0.6 / +0.0 / +2.0 | -0.8 / -0.8 / -1.9 | -0.3 / +1.2 / +5.0 |
| RSI(2) dip | -0.4 / +0.2 / +1.2 | -0.4 / +0.7 / +2.8 | -0.7 / -1.5 / -4.2 | -0.4 / +0.9 / +4.6 |
| Sweep of yesterday's low | -0.8 / -0.7 / -0.4 | -0.7 / +0.1 / +2.0 | -1.1 / -2.0 / -3.6 | -0.6 / +1.4 / +4.9 |
| Squeeze breakout | -0.3 / +0.5 / +1.2 | -0.1 / +0.4 / +2.6 | -0.3 / +0.6 / -1.1 | -0.5 / +1.4 / +4.1 |
| Gap-down reversal | -0.0 / +0.7 / +2.0 | -0.7 / +0.9 / +3.8 | +0.4 / +0.6 / +1.1 | -0.5 / +0.8 / +7.3 |
| New 20-day high (hourly) | -0.0 / +1.3 / +2.5 | +0.2 / +1.7 / +4.1 | -0.6 / -0.1 / -1.3 | +0.4 / +2.4 / +6.4 |

- After one session no signal clears +0.4% net. A same-day or next-day trade on IDX is a bet against the costs.
- The old intraday strategies used 2% to 5% stops, +4% to +5% targets and 12 to 30 bar time stops. A round trip is
  about 0.2R on such a stop: their stop-outs averaged -1.16R to -1.25R, gap stops about -2R.
- What is left is a multi-day hold of a strong stock in a broad market, entered on the hourly chart.

## Finding 4: dip-buying and reversal patterns have no edge of their own here
AB=CD, harmonic zones and liquidity sweeps lose at every horizon in-sample before any filter. They only turn positive
inside the strong-stock, broad-market condition, where every entry is positive. *Interpretation, not measured:* on BTC
and NQ these patterns lean on deep two-sided liquidity and intraday mean reversion. IDX is long-only for a retail
account, most of the 838 stocks are thin, and price moves in runs (pumps, rotations) that do not come back to the level.

## Finding 5: the edge is larger in less liquid stocks
In-sample, new 250-day high: +3.6 / +10.2 on all stocks, +1.8 / +4.1 on stocks trading over Rp 20 bn a day, +8.1 /
+22.3 on stocks priced under 200. Real fills in thin, low-priced stocks are worse than a backtest fill, so the liquid
figure is the more believable one.

## Is the ranking wrong?
Mostly no: 10 of the 11 F strategies lose in-sample too, before any out-of-sample test. Four points are worth knowing.
1. **The hourly test window is one bear market.** Sessions with more than half of stocks above their 200-day average:
   55% of the hourly in-sample window (December 2024 to April 2026), 2% of the out-of-sample window (April to November
   2026). A long-only hourly strategy is being graded on whether it made money while the market fell. With the chassis
   below all eight hourly triggers are positive in-sample and seven are still at or below zero out of sample.
2. **Standing aside is graded as failing.** A market filter leaves few trades in a falling window. Under 30
   out-of-sample trades caps a grade at D; no trades at all reads as F.
3. **"Carried by a few stocks" caps every IDX trend strategy at C.** 23% to 43% of stocks are positive and the median
   stock loses in every strategy that works. That is how IDX pays (Finding 2), so no trend strategy here can grade B
   or A under the rule of 2026-11-25. The rule is Rassam's; it was not changed.
4. **The pooled return is not an account.** It compounds every trade one after another with no capital limit. The
   demo account (one Rp 100 M account under `config/risk.yaml`) skips what does not fit:

| Strategy (before this work) | Pooled OOS return | Demo account | Trades taken / skipped |
|---|---|---|---|
| 52-Week High Hold v4 | +358% | +122% | 181 / 242 |
| 52-Week High Hold v6 | +361% | +98% | 154 / 200 |
| 52-Week High Hold Alt v2 | +245% | +42% | 124 / 122 |
| Calm Uptrend v1 | +117% | +21% | 285 / 429 |
| Calm Uptrend v2 | +52% | +39% | 177 / 114 |
| Elliott Wave 3 v5 | +21% | +3% | 115 / 75 |
| Opening Range Break v1 | -99% | -43% | 527 / 2,067 |
| VWAP Reclaim v1 | -100% | -65% | 1,070 / 7,491 |

   Rassam's rule from 2026-11-26: "do not lower the gain" means the demo account. When two entries arrive in the same
   bar the demo account takes them in ticker order (alphabetical), not best first: a known simplification.

## The IDX chassis: what the re-concepted strategies share
Each strategy keeps its own trigger. Around it:
1. **Market filter:** `breadth(50) > 0.5` (or `> 0.4` where stated). Daily bars read the same session, hourly bars the
   session before. New DSL function, causality-tested (`tests/test_breadth.py`).
2. **At least 3 strength checks** (Rassam: a trade with only 1-2 confluences matched has no strong reason).
   Daily: 200-day average up 3.5% in 20 sessions · close 20% above it · 120-day gain over 30% · signal bar over
   1.4 ATR · volume over 1.3x average. Hourly: 5-session gain over 7.5% · close 6% above the 70-bar EMA · 11% above the
   350-bar EMA · 70-bar EMA up 2% in 35 bars · efficiency over 0.25 · over Rp 12 bn traded a day.
3. **Exit:** 3 ATR stop, no fixed target, a trend exit (close under the 50-day average; hourly: under the 70-bar EMA) or
   a 40-session hold for pullback entries, which start below the trend line.

## Results
Official All IDX batches, junk filter on, old version → new version. Demo account = one Rp 100 M account under
`config/risk.yaml` taking the out-of-sample trades.

| Strategy | Grade | Gates | OOS trades | Win % | Exp R | Demo account | Pooled return | MC median |
|---|---|---|---|---|---|---|---|---|
| Elliott Wave 3 Swing | F → **D** | 2/6 → 4/6 | 190 → 477 | 33.2 → 24.9 | 0.12 → 0.21 | +3.0% → +25.0% | +21.0% → +114.8% | +19.4% → +105.9% |
| Elliott ABC Pullback | F → **C** | 1/6 → 5/6 | 323 → 77 | 43.7 → 28.6 | -0.15 → 0.23 | -3.4% → +15.3% | -40.3% → +15.6% | -40.6% → +13.5% |
| Harmonic PRZ Swing | F → **C** | 1/6 → 5/6 | 194 → 34 | 38.1 → 44.1 | -0.13 → 0.45 | -9.5% → +10.7% | -23.8% → +15.9% | -23.8% → +14.9% |
| Intraday Gap-Down Reversal | F → **D** | 1/6 → 4/6 | 323 → 52 | 37.5 → 48.1 | -0.12 → 0.21 | -19.5% → +10.6% | -33.4% → +10.9% | -33.8% → +10.0% |
| Intraday Opening Range Break | F → **F** | 1/6 → 2/6 | 2594 → 351 | 37.2 → 37.3 | -0.17 → 0.05 | -42.9% → +1.4% | -99.0% → +13.5% | -99.0% → +13.1% |
| Intraday Prior-Day High Break | F → **F** | 1/6 → 1/6 | 1809 → 303 | 41.7 → 32.0 | -0.19 → -0.17 | -35.1% → -0.5% | -97.0% → -42.1% | -97.0% → -42.8% |
| Intraday Squeeze Release | F → **F** | 1/6 → 1/6 | 1572 → 227 | 34.6 → 25.1 | -0.22 → -0.32 | -46.0% → -8.2% | -97.2% → -52.6% | -97.2% → -52.9% |
| Intraday Prior-Day Low Sweep | F → **F** | 1/6 → 1/6 | 2309 → 298 | 31.1 → 32.6 | -0.30 → -0.07 | -34.7% → -13.6% | -99.9% → -20.2% | -99.9% → -21.6% |
| Intraday ABCD Reversal | - → **F** | - → 2/6 | - → 26 | n/a → 34.6 | n/a → -0.10 | n/a → -1.5% | n/a → -2.7% | n/a → -2.7% |
| Intraday VWAP Reclaim | F → **F** | 1/6 → 1/6 | 8561 → 746 | 27.7 → 35.7 | -0.46 → -0.09 | -64.6% → -1.7% | -100.0% → -50.7% | -100.0% → -51.2% |
| Intraday RSI-2 Snapback | F → **F** | 1/6 → 1/6 | 4105 → 451 | 41.8 → 32.6 | -0.16 → -0.07 | -46.9% → -7.9% | -99.9% → -30.1% | -99.8% → -30.3% |

Unchanged: 52-Week High Hold v4 (C, demo +122%), v6 (C, +98%), Alt v2 (C, +42%). A 3-check floor lowers their demo
return (Alt v2 is v6 with the floor), so Rassam's rule keeps them as they are. Calm Uptrend v2 (C, demo +39%) replaced
v1 (D, +21%) earlier the same day.

**Count after this work: 6 strategies at C, 2 at D, 7 at F** (before: 3 C, 1 D, 11 F). Every replaced strategy has a
higher demo-account return than the version it replaced. The 7 at F are hourly strategies: their demo-account loss
fell from between -35% and -65% to between +1% and -14%, and they still do not make money in the 2026 test window.

## Not tested, and how far to trust this
- **Selection.** The breadth rule was found in-sample and checked out of sample once. The chassis versions were then
  looked at out of sample: swing strategies once, hourly strategies twice (40% then 50% breadth). The 50% gate for
  Elliott Wave 3 was preferred over 40% after seeing both. These are candidates, not proven edges.
- **One year carries the daily results:** 2025 (breadth above 50% on 61% of sessions). 2022 and 2023 had 6% and 8%.
- Tick size is not modelled. No forward test has run. Survivorship: the universe is today's listing.
- Short selling, foreign flow and broker flow were not part of this study.

## What to do
1. Trade nothing new while `breadth(50)` is under 40%. On 2026-11-25 it read 15%: every strategy here stands aside.
2. Treat the 52-Week High family as the core. The re-concepted strategies are additions to forward-test.
3. Keep `make breadth` fresh (a stocks batch does it; the Brief and Screener refresh it when it is a day old).
4. Decide whether a strategy that stands aside in a falling window should read "not graded" instead of F.

## Round 3 (2026-11-26, later): more confluences, and what a B or A needs
Rassam asked for more confluences, better strategies, and what makes a B or A strategy, without lowering the demo
return of the previous versions. Three research agents worked one family each (trend, pullback, hourly) on in-sample
trades, with out-of-sample looks rationed and logged; the lead then ran every candidate as an official batch.

### What makes a B or A, and why almost nothing here reaches it
The grade rule: all six gates pass, at least half of the stocks that traded are positive, and the median stock is
positive (B); plus a score of 80 (A).
- **On IDX the share of winning stocks is the win rate.** About half the stocks that trade do so once (52-Week v6:
  127 of 268; Elliott Wave 3: 167 of 242), so a stock is "positive" when its one trade won. Across 28 in-sample runs:
  share of winning stocks ≈ 41.9% + 0.84 × (win rate − 36.9%). Half the stocks winning needs a win rate near 47%
  in-sample, about 50% in practice, because the out-of-sample share runs 2 to 9 points lower.
- **Trend strategies win 25% to 37% of the time and live on a few large winners.** Raising the win rate means selling
  those winners. 52-Week v6, in-sample (baseline: +0.32R, demo +76.8%, 43% of stocks positive):

| Exit change | Expectancy | Demo account | Stocks positive |
|---|---|---|---|
| Target at 2R | +0.12R | +29.5% | 49% |
| Target at 3R | +0.19R | +13.5% | 45% |
| Out on the first profit after 30 sessions | +0.24R | +48.3% | 42% |
| 40-session cap | +0.28R | +43.2% | 42% |
| Trailing line 2 ATR | +0.20R | +47.1% | 38% |
| Trailing line 4 ATR | +0.49R | +77.7% | 41% |
| Six checks, at least 4, target 2R (best mix) | +0.25R | +32.7% | 49% |

  Reaching 49% costs 60% to 80% of the expectancy and about half of the demo return, and still misses 50%.
- **Pullback patterns: the same wall.** Elliott ABC with "out on the first profit" after 10, 20 or 30 sessions wins 64%,
  60% or 55% of the time at +0.06R, +0.02R and −0.01R. A trend edge and half the stocks winning do not coexist.
- **Hourly strategies:** 31% to 49% of stocks positive after this round's filters, median stock negative.
- **The one shape that clears the cap is a short-hold dip reversal.** Gap-Down Reversal v3 out of sample: 65% of trades
  win, 65% of stocks positive, median stock +0.13R. It has 54 trades, under the 100-trade gate, and seven months of
  hourly history cannot supply more. So its ceiling is C today.
- **What a B would take:** 100 or more out-of-sample trades from an entry that wins about half the time with positive
  expectancy. Nothing tested on IDX daily bars does that. More hourly history (the data provider keeps 720 days) or a
  second dip-reversal trigger would be the two honest ways to try.

### Confluences that hold (in-sample across several strategies)
Daily trend family (52-Week v4, v6, Alt, Calm Uptrend, Elliott Wave 3). Expectancy with / without the condition on v6:
- `breadth(200) > 0.5`: +0.62R / +0.12R (41% of trades). Holds in 4 of 5. As a real out-of-sample run the per-trade
  gain held on the 52-Week family (+0.81R against +0.63R) with a lower demo return (fewer trades), and it **failed** on
  Calm Uptrend (+0.06R).
- `ma50 > 1.15 * ma200`: +0.68R / +0.07R · `close > 2 * lowest(close, 250)`: +0.51R / +0.19R · `roc(close, 120) > 30`:
  +0.49R / +0.06R. All five strategies.
- New: `pct_rank(bb_width(close, 20, 2), 250) < 70` (bands not stretched): +0.48R / +0.08R, and the win rate rises
  from 30% to 42%. All five.
- New: at least 2 of the last 3 closes up: +0.45R / −0.04R. All five.
- IHSG above its own 200-day average: +0.38R / +0.11R. No DSL function for the index yet.
- A wider trailing exit (4 ATR instead of 3) is the change that paid on the demo account.

Hourly family (all seven). Pooled in-sample, better with the condition in 7 of 7, and at neighbouring thresholds:
- `breadth(20) < 0.65`: +0.19R / −0.11R. Entries late in a broad rally are the losers. It still holds with April 2026
  left out.
- `pct_rank(atr(14) / close * 100, 350) < 75` (calm volatility): +0.18R / +0.03R.
- `sma(volume, 7) / sma(volume, 140) < 2` (no volume climax): +0.15R / −0.01R.
- All three together: +0.31R against +0.03R (2,233 of 8,328 trades).
- Also strong, left out to keep the trade count: close 30% above the 700-bar EMA (+0.22R / +0.02R).

Pullback family:
- Elliott ABC: breadth is a clean dial (in-sample expectancy rises from +0.02R at 40% to +0.38R at 55%). "Bar closes
  up" removes trades and adds nothing.
- Harmonic: the strength checks carry the edge (at 2 of 5 it is −0.10R). A smaller swing size triples the trades.
- Gap-Down: the 70-bar EMA exit was the damage (61 exits at −0.42R). Gaps beyond −3% lose.

### What did not hold
- Breadth rising (`breadth(50)` against 10 sessions ago) and short-term breadth above the 50-day reading: worse when
  true on the trend family. An entry during a short dip inside a broad market does better.
- A base of 60 or more sessions, a rising 20/100-day volume ratio, `efficiency(close, 20) > 0.4`: worse when true.
- No effect: `breadth(20) > 0.5` on daily bars, ADX above 25, weekday, hour of day, the gap against yesterday's close.
- `mfi(14) < 80` on Elliott Wave 3: +0.70R / +0.01R in-sample, failed out of sample (demo −0.3%).
- `breadth(200)` on the hourly strategies could not be judged: 1.6% of in-sample trades had it under 40%.
- Elliott ABC and Harmonic, loosened for more trades: strong in-sample (ABC 142 trades, +0.27R, demo +44%; Harmonic 143
  trades, +0.51R, demo +90%), and out of sample the demo return fell (ABC −10.7% against +15.3%; Harmonic +3.6% and
  +5.3% against +10.7%). Both stay as they were. In-sample plateaus are weak evidence for thin pattern strategies.
- Breadth and IHSG conditions do not carry from ABC to Harmonic: the signs are opposite.

### Official results of round 3 (All IDX, junk filter on)
| Strategy | Version | Grade | Gates | OOS trades | Win % | Exp R | Demo account | Stocks positive | Outcome |
|---|---|---|---|---|---|---|---|---|---|
| 52-Week High Hold Alt | v2 → v3 | C → C | 6/6 → 6/6 | 246 → 242 | 31.7 → 31.8 | 0.57 → 0.63 | +42.1% → +46.3% | 37% → 37% | **replaced** |
| Elliott Wave 3 Swing | v7 → v8 | D → C | 4/6 → 5/6 | 477 → 459 | 24.9 → 28.5 | 0.21 → 0.26 | +25.0% → +34.4% | 29% → 34% | **replaced** |
| Intraday Gap-Down Reversal | v2 → v3 | D → C | 4/6 → 5/6 | 52 → 51 | 48.1 → 64.7 | 0.21 → 0.35 | +10.6% → +11.1% | 47% → 65% | **replaced** |
| Intraday VWAP Reclaim | v2 → v3 | F → C | 1/6 → 6/6 | 746 → 205 | 35.7 → 40.0 | -0.09 → 0.16 | -1.7% → +7.9% | 33% → 46% | **replaced** |
| Intraday Prior-Day High Break | v2 → v3 | F → C | 1/6 → 5/6 | 303 → 62 | 32.0 → 43.5 | -0.17 → 0.19 | -0.5% → +3.7% | 30% → 47% | **replaced** |
| Intraday RSI-2 Snapback | v2 → v3 | F → D | 1/6 → 4/6 | 451 → 93 | 32.6 → 41.9 | -0.07 → 0.15 | -7.9% → -1.8% | 34% → 40% | **replaced** |
| Intraday Opening Range Break | v2 → v3 | F → C | 2/6 → 5/6 | 351 → 66 | 37.3 → 48.5 | 0.05 → 0.33 | +1.4% → +4.5% | 37% → 43% | **replaced** |
| Intraday Squeeze Release | v2 → v3 | F → D | 1/6 → 2/6 | 227 → 50 | 25.1 → 38.0 | -0.32 → 0.04 | -8.2% → +3.2% | 24% → 39% | **replaced** |
| Intraday Prior-Day Low Sweep | v2 → v3 | F → D | 1/6 → 2/6 | 298 → 74 | 32.6 → 33.8 | -0.07 → 0.08 | -13.6% → -2.6% | 31% → 32% | **replaced** |
| Intraday ABCD Reversal | v2 → v3 | F → D | 2/6 → 5/6 | 26 → 4 | 34.6 → 75.0 | -0.10 → 0.19 | -1.5% → +0.8% | 38% → 75% | **replaced** |

Kept as they were: 52-Week High Hold v4 (C, demo +122%) and v6 (C, +98%): an eight-check floor raised expectancy
(v6 +0.49R → +0.53R) and lowered the demo return (+98% → +87%; v4 +122% → +119%). Calm Uptrend v2 (C, +39%). Elliott ABC
v2 (C, +15%) and Harmonic v2 (C, +11%).

**Count after round 3: 11 strategies at C, 4 at D, none at F** (start of the day: 3 C, 1 D, 11 F). VWAP Reclaim v3 passes
all six gates; the cap on the share of winning stocks (46%) holds it at C. No file was replaced by one with a lower
demo-account return.

### Three things about the measuring stick itself
1. **The demo account is noisy.** Same-bar entries are taken in ticker order. Reordering only those ties moves the
   in-sample demo return of 52-Week v6 between +55% and +92% (10th to 90th percentile, median +73%). A gap under about
   20 points between two versions is noise. Rassam's rule (the demo return must not fall) was still applied as written.
2. **In-sample is per stock, not per date.** It is the first 70% of each stock's own bars, so a stock listed late has
   "in-sample" trades in months that are out-of-sample for the others. The hourly in-sample sets contain the April 2026
   rebound and about 50 entries from July to September 2026.
3. **Many conditions were screened** (about 30 for the hourly filters alone). The ones kept hold across all strategies
   of a family and at neighbouring thresholds, which lowers the risk and does not remove it.

Out-of-sample looks in round 3: trend family 8 (two per strategy, Calm Uptrend one), pullback family 6 (two per
strategy), hourly family 7 (one per strategy, the last allowed). Every look is in the agents' logs; failed ones are
listed above.

Related: [[Market Breadth]] · [[2026-11-26 IDX strategy refit, confluence floor]] · [[2026-11-24 IDX Brief day-by-day]] ·
[[Cross-Sectional Momentum]] · [[Strategy Grades]]
