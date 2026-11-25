---
type: concept
status: draft
family: Classical
aliases: ['Candlestick', 'Candle', 'Hammer', 'Doji', 'Marubozu', 'Engulfing', 'Morning Star', 'Evening Star', 'Three White Soldiers', 'Three Black Crows', 'Shooting Star', 'Hanging Man', 'Tweezer', 'Piercing Line', 'Dark Cloud Cover', 'Spinning Top']
detector: edgewise.ta.candles:candle / body_pct / shadow_ratio / range_norm
tags: [concept, classical, candlestick, price-action]
source: claude
updated: 2026-11-25
---
# Candlestick Patterns

## Definition
A candle is one period's open, high, low and close drawn as a **body** (open to close) and two **shadows** (body to
high, body to low). Green: close above open. Red: close below open. A candlestick pattern is a shape of one to three
candles read as a hint about who is in control, buyers or sellers. How a chart is built: [[Chart Construction]].

Learned from CreepyStocks, "Konstruksi Grafik & Candlestick" (Technical Analysis Module Part III, 40 pages, given by
Rassam on 2026-11-25). The module's own last slide: a candle pattern is useful "only as a view of the trend's
direction, not 100% certainty", and its motto ends "so they say".

### The four numbers of a candle (the module's "candle maths")
| Number | Formula | Reading |
|---|---|---|
| Range | R = high − low | the period's whole movement |
| Body | B = \|close − open\| | the push in one direction |
| Body % | B ÷ R × 100 | above 70 = a strong candle |
| Shadow ratio | upper shadow ÷ lower shadow | above 2 = pressure from above; below 0.5 = from below |

Worked example (tested in `tests/test_candles.py`): O 100, H 120, L 95, C 115 gives R 25, B 15, body 60%, both shadows 5,
ratio 1.0.

**Size is relative.** Range ÷ ATR(14) says how big a candle is for that stock: under 0.5 very small (consolidation,
avoid), 0.5 to 1 normal, 1 to 1.5 big (wider stop), 1.5 to 2 very big (news or breakout), over 2 an outlier (needs
confirmation: false move or capitulation). The module writes ATR as the simple average of the true range; Wilder's ATR,
which the app and most platforms use, smooths it (previous ATR × 13 + today's true range, ÷ 14). The simple average is
only its first value.

## Objective detection rule
`candle(name, trend)` in `src/edgewise/ta/candles.py`: True on the **last** bar of the pattern, using closed bars only.
C1, C2, C3 are the pattern's candles in order. "Downtrend" / "uptrend" = the close just before the pattern is below /
above the close `trend` bars earlier (the module says "a clear downtrend" with no number).

| `name` | Reading | Rule as coded (the module's numbers) |
|---|---|---|
| `hammer` | bullish | lower shadow ≥ 2 × body, upper shadow ≤ 0.1 × body, body > 0, after a downtrend |
| `hanging_man` | bearish | the hammer's shape after an uptrend ("the context is the difference") |
| `inverted_hammer` | bullish | upper shadow ≥ 2 × body, lower shadow ≤ 0.1 × body, body under 30% of range, after a downtrend |
| `shooting_star` | bearish | the inverted hammer's shape after an uptrend |
| `marubozu_bull` / `marubozu_bear` | continuation | body ≥ 95% of range and range ≥ ATR(14) |
| `doji` | indecision | body ≤ 5% of range |
| `dragonfly_doji` | bullish | doji, lower shadow ≥ 2/3 of range, upper shadow ≤ 5%, after a downtrend |
| `gravestone_doji` | bearish | the mirror, after an uptrend |
| `spinning_top` | indecision | body ≤ 30% of range (and not a doji), each shadow ≥ 30%, shadows within 20% of range of each other |
| `engulfing_bull` | bullish | C1 red; C2 green with open ≤ C1 close, close ≥ C1 open and a bigger body; after a downtrend |
| `engulfing_bear` | bearish | the mirror, after an uptrend |
| `piercing` | bullish | C1 big red; C2 green, opens at or below C1's **low**, closes above the middle of C1's body but below its open |
| `dark_cloud` | bearish | C1 big green; C2 red, opens at or above C1's **high**, closes below the middle of C1's body but above its open |
| `tweezer_bottom` | bullish | C1 red, C2 green, lows within 0.2%, C2 closes above C1's close, after a downtrend |
| `tweezer_top` | bearish | the mirror on highs, after an uptrend |
| `morning_star` | bullish | C1 big red; C2's body under 30% of C1's and wholly below C1's close; C3 green closing above the middle of C1's body |
| `evening_star` | bearish | the mirror, after an uptrend |
| `three_white_soldiers` | bullish | three green candles, each body over half its range, each opening inside the previous body and closing higher |
| `three_black_crows` | bearish | the mirror |

Edgewise's own numbers, where the module gives none: a "big" candle is body ≥ 50% of range **and** range ≥ ATR(14); the
trend look-back is 10 bars; the star's gap is between bodies ("real bodies do not overlap"), not between whole candles.

Also in the DSL: `body_pct()`, `shadow_ratio()`, `range_norm(n)`.

## Parameters
| Name | Default | Notes |
|---|---|---|
| name | (required) | one of the 20 names above |
| trend | 10 | bars for the prior-trend test; 0 = shape only |

## How the module says to trade them
- **Wait for the close.** Never read a pattern from a bar that is still forming. Daily and weekly bars are the most
  reliable; M1 and M5 are too low for a swing.
- **Three entries.** *Aggressive*: as the pattern forms (better price, more false starts). *Conservative*: after the
  pattern closes and the next candle agrees, e.g. a close above the hammer's high (the module's choice for beginners).
  *Breakout*: when price breaks the pattern's high or low (safest, furthest away).
- **Stop** beyond the pattern's far end (under the hammer's low, under C2's low for a morning star). **Targets**: the
  nearest level first, then 2 to 3 times the risk. Skip anything under 1.5 reward to risk. Trail the stop after +1R.
- **Context first.** A single candle in a sideways market means nothing. A hammer in an uptrend is not a reversal.
  A doji and a spinning top are never entries by themselves, only a pause.
- **Confluence beats any single pattern.** The module's ranking: a pattern at a tested support or resistance is "maximum
  power"; at a trend line touched for the third time or more, "high" ([[Support and Resistance]], [[Trend Line]]).
  With a chart pattern, the pattern says **where**, the candle says **when** ([[Chart Patterns]]).
- High volume strengthens a pattern; thin volume is a warning.
- "The more candles in the pattern, the stronger the signal."

## Variants and where schools disagree
Checked against TA-Lib's source, Steve Nison's site, StockCharts and Bulkowski (2026-11-25):
- **Hammer.** Nison and Bulkowski agree on a lower shadow at least twice the body. The upper-shadow limit of 0.1 × body
  is in no source found. TA-Lib asks only for a lower shadow longer than the body itself and an upper shadow under 10% of
  the average 10-bar range.
- **Doji.** No source uses "5% of the candle's own range". TA-Lib: body ≤ 10% of the **average** range of the last 10
  bars. StockCharts: it depends on price and volatility. The 2/3 rule for the dragonfly, 95% for the marubozu and
  30/30/30 for the spinning top are the module's own numbers.
- **Piercing / dark cloud.** Agree, including the open beyond the prior low or high (Bulkowski, TA-Lib).
- **Morning / evening star.** The third candle should close "well into" the first body (Nison) or above its midpoint
  (StockCharts, Bulkowski). TA-Lib's default is 30% into the body. The gap is part of the classic definition; on markets
  that trade around the clock gaps hardly exist (below: 3 morning stars in 17,276 BTC bars).
- **Trend.** TA-Lib's patterns do **not** test the prior trend at all, so its "hammer" also fires in uptrends.
- **What "works" means.** Bulkowski counts a "reversal" when price later closes above the top of the pattern, which is
  a breakout test, not a return. By that measure his hammer reverses 60% of the time and the morning star 78%, while his
  hanging man is "a bullish continuation pattern 59% of the time" and his tweezers bottom a "bearish continuation 52% of
  the time". Even the names do not survive his own counts.
- **History.** The module says 18th-century Japan. Sources differ: Munehisa Homma (18th century) gets much of the
  credit, StockCharts (citing Nison) dates candle charts to after 1850, and one paper says the 1600s. Steve Nison
  brought them to the West (*Japanese Candlestick Charting Techniques*, 1991).

Patterns the module leaves out (one line each): **harami** (a small body inside the previous large body; *harami cross*
when it is a doji), **three inside up/down** (a harami, then a close beyond it), **three outside up/down** (an engulfing,
then a further close), **kicker** (a marubozu, a gap, an opposite marubozu), **abandoned baby** (a doji gapped away from
both neighbours), **rising/falling three methods** (a tall candle, three small ones inside it, another tall one),
**belt hold** (opens at its low and closes far above), **tasuki gap**, **window** (Nison's word for a gap),
**long-legged doji**. Western cousins: **inside bar**, **outside bar**, **key reversal**, **NR4/NR7** (narrowest range of
4 or 7 bars), **pin bar**. None is coded.

## Pitfalls
- **The pattern is complete only at its close**, so the earliest honest entry is the next open. A backtest that buys the
  hammer's close has no lookahead; one that buys its low does.
- **The trend test and the shape are separate claims.** After a 10-bar fall, IDX stocks kept falling on average whether
  or not a "reversal" candle appeared (below). Always compare a pattern with other bars in the same trend state.
- **Tick grid.** On IDX one tick is about 0.44% of the price at the median stock and up to 1%, so tiny bodies are common: about one liquid bar in ten is a
  doji, and almost all of those have open exactly equal to close (table below). A doji there is often just a quiet day.
- **Missing opens.** The exchange's daily summary has no opening price for many stocks before 2025. A candle needs a
  real open. See [[Data Sources]] (known quirks) and the correction in [[IDX Brief Picks]].
- With 20 patterns and two entry styles, about two "significant" results are expected by chance.

## Measured (2026-11-25): what follows each pattern?
`scripts/research/ta_modules/m1_candles.py`. Entry at the next bar's open; return to the close 5 bars later; gross, no
costs. **Excess** = the pattern's return minus the return of bars in the same trend state that are not the pattern, on
the same day. **Confirmed** = the next bar closed beyond the pattern bar's high (bullish) or low (bearish), entry one
bar later, compared with same-trend bars that were confirmed the same way. t is clustered by date.

IDX daily, 2021-12-13 to 2026-11-09, 208 stocks that were liquid on at least 100 sessions, 120,068 liquid stock-days. Source: the exchange's daily summaries, split-adjusted (`edgewise.brief.data.panel`). Liquid = the brief's rule (median value traded over 20 sessions of Rp10bn or more, price Rp100 or more, traded on each of the last 5 sessions).

All liquid bars: mean 5-bar return -0.19%, up after 5 bars 43.7%. After a 10-bar fall: -0.37%, up 43.4%. After a 10-bar rise: +0.02%, up 44.0%. ("Up" means strictly above the entry; unchanged closes count as not up.)

**IDX daily, whole period**

| Pattern | Reading | Events | Per 1,000 bars | Mean 5-bar return | Excess | t | Share confirmed | Confirmed excess | t |
|---|---|---|---|---|---|---|---|---|---|
| `hammer` | bullish | 1,843 | 15.35 | -0.51% | +0.10% | +0.7 | 31% | +0.22% | +0.7 |
| `inverted_hammer` | bullish | 1,286 | 10.71 | -0.23% | +0.17% | +0.9 | 14% | -0.30% | -0.5 |
| `dragonfly_doji` | bullish | 463 | 3.86 | -0.47% | +0.08% | +0.3 | 32% | -0.00% | -0.0 |
| `engulfing_bull` | bullish | 2,711 | 22.58 | -0.61% | -0.28% | -1.8 | 28% | +0.10% | +0.4 |
| `piercing` | bullish | 146 | 1.22 | -1.29% | -0.61% | -1.3 | 23% | -1.94% | -2.1 |
| `tweezer_bottom` | bullish | 2,127 | 17.71 | -0.62% | -0.33% | -2.5 | 24% | +0.10% | +0.3 |
| `morning_star` | bullish | 43 | 0.36 | -1.10% | -0.69% | -0.7 | 23% | +0.53% | +0.5 |
| `marubozu_bull` | bullish | 957 | 7.97 | +0.07% | +0.20% | +0.6 | 39% | +1.06% | +1.6 |
| `three_white_soldiers` | bullish | 142 | 1.18 | +0.94% | +0.81% | +1.0 | 32% | +0.43% | +0.3 |
| `hanging_man` | bearish | 1,812 | 15.09 | -0.26% | -0.15% | -0.9 | 13% | +0.62% | +1.5 |
| `shooting_star` | bearish | 1,475 | 12.28 | +0.28% | +0.06% | +0.3 | 35% | -0.37% | -1.1 |
| `gravestone_doji` | bearish | 289 | 2.41 | +0.95% | +0.60% | +0.9 | 45% | +2.09% | +1.8 |
| `engulfing_bear` | bearish | 3,947 | 32.87 | -0.20% | -0.16% | -1.1 | 35% | +0.10% | +0.4 |
| `dark_cloud` | bearish | 279 | 2.32 | +0.10% | +0.09% | +0.2 | 34% | -0.28% | -0.4 |
| `tweezer_top` | bearish | 1,833 | 15.27 | -0.19% | -0.19% | -1.1 | 29% | +0.11% | +0.4 |
| `evening_star` | bearish | 62 | 0.52 | +1.87% | +1.19% | +1.4 | 34% | +1.14% | +0.7 |
| `marubozu_bear` | bearish | 1,342 | 11.18 | -0.38% | -0.09% | -0.3 | 44% | -0.07% | -0.2 |
| `three_black_crows` | bearish | 899 | 7.49 | -0.99% | -0.58% | -2.2 | 37% | -1.48% | -2.9 |
| `doji` | neutral | 11,895 | 99.07 | -0.05% | +0.02% | +0.2 | 20% | +0.03% | +0.2 |
| `spinning_top` | neutral | 6,323 | 52.66 | -0.07% | +0.13% | +1.2 | 20% | -0.23% | -0.9 |

Does it hold in both halves? The rows that reached |t| ≥ 2 above:

| Pattern | first part (to 2025-05-31): excess (t) | confirmed excess (t) | second part (after 2025-05-31): excess (t) | confirmed excess (t) |
|---|---|---|---|---|
| `piercing` | -0.06% (-0.1) | -0.96% (-0.9) | -1.43% (-2.4) | -4.66% (-3.5) |
| `tweezer_bottom` | -0.22% (-1.5) | +0.26% (+0.8) | -0.60% (-2.3) | -0.38% (-0.6) |
| `three_black_crows` | -0.36% (-1.1) | -1.34% (-2.1) | -1.00% (-2.1) | -1.73% (-2.0) |

Does a level or volume help? The seven bullish (or bearish) reversal patterns as one group, split two ways:

| Group and split | Yes: events | mean | excess | t | went the pattern's way | No: events | mean | excess | t | went the pattern's way |
|---|---|---|---|---|---|---|---|---|---|---|
| Bullish reversal, at support (`near_support(10, 0.15, 3)`) | 1,036 | -1.08% | -0.47% | -2.2 | 38.3% | 6,813 | -0.42% | -0.07% | -0.8 | 42.4% |
| Bullish reversal, volume above its 20-bar average | 2,716 | -0.51% | -0.07% | -0.4 | 41.5% | 5,133 | -0.50% | -0.16% | -1.6 | 42.0% |
| Bearish reversal, at resistance (`near_resistance(10, 0.15, 3)`) | 988 | -0.09% | -0.28% | -1.3 | 50.5% | 7,744 | -0.05% | -0.05% | -0.5 | 52.6% |
| Bearish reversal, volume above its 20-bar average | 2,998 | +0.06% | +0.05% | +0.3 | 51.7% | 5,734 | -0.11% | -0.14% | -1.2 | 52.7% |

The tick-size effect on IDX:

| Price band | Liquid bars | Doji | Open = close exactly |
|---|---|---|---|
| under Rp200 (tick Rp1) | 9,174 | 11.6% | 11.9% |
| Rp200 to 500 (tick Rp2) | 15,292 | 10.7% | 10.8% |
| Rp500 to 2,000 (tick Rp5) | 48,578 | 10.8% | 10.7% |
| Rp2,000 to 5,000 (tick Rp10) | 24,915 | 8.1% | 7.8% |
| Rp5,000 and up (tick Rp25) | 22,109 | 8.8% | 8.3% |

BINANCE:BTCUSDT 4h, 2019-01-01 to 2026-11-20, 17,276 bars. All bars: mean 5-bar return +0.122%, up after 5 bars 51.9%. t here treats each bar as independent.

**BTCUSDT 4h, whole period**

| Pattern | Reading | Events | Per 1,000 bars | Mean 5-bar return | Excess | t | Share confirmed | Confirmed excess | t |
|---|---|---|---|---|---|---|---|---|---|
| `hammer` | bullish | 49 | 2.84 | -0.23% | -0.32% | -1.1 | 37% | +0.20% | +0.5 |
| `inverted_hammer` | bullish | 17 | 0.98 | too few | | | | | |
| `dragonfly_doji` | bullish | 5 | 0.29 | too few | | | | | |
| `engulfing_bull` | bullish | 735 | 42.54 | +0.00% | -0.10% | -1.0 | 31% | -0.21% | -1.0 |
| `piercing` | bullish | 0 | 0.00 | too few | | | | | |
| `tweezer_bottom` | bullish | 786 | 45.50 | +0.16% | +0.08% | +0.9 | 31% | +0.32% | +1.6 |
| `morning_star` | bullish | 3 | 0.17 | too few | | | | | |
| `marubozu_bull` | bullish | 29 | 1.68 | too few | | | | | |
| `three_white_soldiers` | bullish | 66 | 3.82 | +0.60% | +0.48% | +1.4 | 23% | -0.56% | -0.7 |
| `hanging_man` | bearish | 40 | 2.32 | -0.01% | -0.16% | -0.4 | 5% | -0.33% | +nan |
| `shooting_star` | bearish | 43 | 2.49 | -0.52% | -0.67% | -2.0 | 40% | -0.08% | -0.2 |
| `gravestone_doji` | bearish | 5 | 0.29 | too few | | | | | |
| `engulfing_bear` | bearish | 853 | 49.37 | +0.12% | -0.03% | -0.4 | 26% | +0.06% | +0.3 |
| `dark_cloud` | bearish | 1 | 0.06 | too few | | | | | |
| `tweezer_top` | bearish | 1,055 | 61.07 | +0.14% | -0.00% | -0.0 | 27% | -0.08% | -0.6 |
| `evening_star` | bearish | 1 | 0.06 | too few | | | | | |
| `marubozu_bear` | bearish | 22 | 1.27 | too few | | | | | |
| `three_black_crows` | bearish | 38 | 2.20 | +0.26% | +0.14% | +0.2 | 29% | -0.38% | -0.3 |
| `doji` | neutral | 1,072 | 62.05 | +0.05% | -0.07% | -0.9 | 22% | +0.16% | +0.8 |
| `spinning_top` | neutral | 1,641 | 94.99 | +0.08% | -0.05% | -0.7 | 20% | -0.00% | -0.0 |

Reading it:
- **No bullish pattern beat its comparison on IDX daily.** After each of the seven bullish reversal patterns the average
  5-bar return was negative. The largest effects point the wrong way: the tweezer bottom and the confirmed piercing line
  were followed by returns below their comparison.
- **Waiting for confirmation did not rescue them.** No confirmed bullish pattern has a t above 2.
- **A level made it worse, not better.** Bullish reversal candles at `near_support` did worse than the same candles away
  from support. This is the module's "maximum power" setup, and on these 1,036 events it is the weakest.
- **Three black crows is the one effect that repeats**: lower returns after it in both halves, more so once confirmed.
  It is a bearish continuation, so on a long-only market it is a reason to stay out or get out, not an entry.
- **BTC 4h shows nothing** beyond one small sample (43 shooting stars). Gap patterns barely occur there.
- Every number is before costs. An IDX round trip costs about 1.3% ([[IDX]]).

**Verdict:** the patterns are kept as vocabulary and as DSL conditions for testing confluences, and the three black
crows as an exit flag worth a forward test. None is a buy signal. This is one market over five years; it agrees with
most of the published tests below.

## Evidence from published studies (abstracts read 2026-11-25)
| Study | Market and period | Result in the authors' words |
|---|---|---|
| Marshall, Young and Cahan (2008) | Japan, 1975–2004 | "not profitable in the Japanese equity market ... no evidence candlestick technical trading strategies add value" |
| Horton (2009) | 349 US stocks | "finding little value in the use of candlesticks" |
| Duvinage et al. (2013) | DJIA 30 stocks, 5-minute bars | "no single candlestick rule beats the buy-and-hold strategy after transaction costs" |
| Thailand SET50 study (2017) | 2006–2016 | "mean returns of most patterns are not statistically different from zero" |
| Caginalp and Laurent (1998) | S&P 500 stocks, 1992–1996 | "statistical significance at the level of 36 standard deviations ... a profit of almost 1% during a two-day holding period" (no costs in the abstract) |
| Lu, Shiu and Liu (2012); Lu (2014) | Taiwan, 2002–2008; 1992–2009 | "three bullish reversal patterns are profitable"; "four patterns are profitable ... after transaction costs" |
| Crypto, 68 patterns on 23 coins | recent | "of little use ... may be a false trading signal" |

Most find nothing; the exceptions are Taiwan and one US study without costs. Marshall, Young and Rose (2006, the DJIA
study usually cited first) could not be opened. No return study on IDX stocks was found.

## Data required
OHLC bars with a real open. Volume for the volume check.

## Used by
- No strategy yet. Candidates for a test: `candle('three_black_crows')` as an exit or filter.

## Sources (opened 2026-11-25)
- TA-Lib source: [candle settings](https://raw.githubusercontent.com/TA-Lib/ta-lib/main/src/ta_common/ta_global.c) and the `ta_func/ta_CDL*.c` files
- [Nison's site, candlestick patterns](https://candlecharts.com/candlestick-patterns/) ·
  [StockCharts, candlestick pattern dictionary](https://chartschool.stockcharts.com/table-of-contents/chart-analysis/candlestick-charts/candlestick-pattern-dictionary) ·
  [StockCharts, ATR](https://chartschool.stockcharts.com/table-of-contents/technical-indicators-and-overlays/technical-indicators/average-true-range-atr)
- Bulkowski: [hammer](https://www.thepatternsite.com/Hammer.html) · [hanging man](https://www.thepatternsite.com/HangingMan.html) ·
  [bullish engulfing](https://www.thepatternsite.com/BullEngulfing.html) · [morning star](https://www.thepatternsite.com/MorningStar.html) ·
  [tweezers bottom](https://www.thepatternsite.com/TweezersBottom.html)
- Studies: [Marshall, Young and Cahan 2008](https://link.springer.com/article/10.1007/s11156-007-0068-1) ·
  [Horton 2009](https://ideas.repec.org/a/eee/quaeco/v49y2009i2p283-294.html) ·
  [Duvinage et al. 2013](https://ideas.repec.org/a/taf/quantf/v13y2013i7p1059-1070.html) ·
  [Thailand 2017](https://ideas.repec.org/a/sae/sagope/v7y2017i4p2158244017736799.html) ·
  [Caginalp and Laurent 1998](https://econpapers.repec.org/RePEc:taf:apmtfi:v:5:y:1998:i:3-4:p:181-205) ·
  [Lu, Shiu and Liu 2012](https://ideas.repec.org/a/wly/revfec/v21y2012i2p63-68.html) ·
  [Lu 2014](https://ideas.repec.org/a/eee/pacfin/v26y2014icp65-78.html) ·
  [crypto, 68 patterns](https://repository.eduhk.hk/en/publications/do-candlestick-patterns-work-in-cryptocurrency-trading/)
