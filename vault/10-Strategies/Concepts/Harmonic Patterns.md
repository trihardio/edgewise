---
type: concept
status: draft
family: Classical
aliases: ['XABCD', 'Harmonic', 'Gartley', 'Bat', 'Butterfly', 'Crab', 'Cypher', 'Shark', '5-0', 'AB=CD', 'Three Drives', 'PRZ']
detector: edgewise.ta.harmonic:classify / project
tags: [concept, classical, fibonacci, harmonic]
source: claude
updated: 2026-11-25
---
# Harmonic Patterns

## Definition
A harmonic pattern is a run of swings, usually five points named X, A, B, C, D, whose legs stand in set Fibonacci
ratios to each other. The last point, D, is where the pattern "completes" and a reversal is expected. The band of
prices around D is the **PRZ** (potential reversal zone). A pattern with a low at D is bullish; with a high at D,
bearish (the same picture upside down).

How the legs are measured (all as plain ratios of price distance):

| Name here | What it is | Read as |
|---|---|---|
| XB | AB ÷ XA | how far B retraces the first leg |
| AC | BC ÷ AB | how far C retraces AB |
| BD | CD ÷ BC | how far the last leg projects BC |
| XD | AD ÷ XA | where D sits on the first leg: under 1 = inside X..A, over 1 = beyond X |

Learned from CreepyStocks, "Harmonic Pattern" (Modul Lanjutan Expert, 17 pages, given by Rassam on 2026-11-25), and
checked against Scott Carney's own pattern pages and TradingView's drawing-tool help (sources at the end).

## The patterns
| Pattern | B (XB) | C | D | Remaining legs (source) | Module against the source |
|---|---|---|---|---|---|
| Gartley | 0.618 | AC 0.382–0.886 | **0.786 of XA** | BD 1.13–1.618, AB=CD (Carney) | agrees on B and D; leaves out BD |
| Bat | 0.382–0.50 | AC 0.382–0.886 | **0.886 of XA** | BD at least 1.618 (Carney) | agrees on D; Carney's rule for B is "less than 0.618, preferably 0.50 or 0.382" |
| Alternate Bat | 0.382 or less | AC 0.382–0.886 | **1.13 of XA** (just past X) | BD at least 2.0 (Carney) | agrees |
| Butterfly | 0.786 | AC 0.382–0.886 | **1.272–1.618 of XA** (past X) | BD 1.618–2.24 (vendor page only) | agrees with TradingView; Carney's own page could not be opened |
| Crab | 0.382–0.618 | AC 0.382–0.886 | **1.618 of XA** | BD 2.618–3.618 (Carney) | agrees |
| Deep Crab | 0.886 | AC 0.382–0.886 | **1.618 of XA** | BD 2.24–3.618 (Carney) | agrees |
| Cypher | 0.382–0.618 | **beyond A**: XC 1.272–1.414 of XA | **0.786 of XC** | none | TradingView's help says XC 1.13–1.414; the module and two other pages say 1.272–1.414 |
| Shark | points are O X A B C | AB 1.13–1.618 of XA; BC 1.618–2.24 of AB | **C at 0.886–1.13 of OX** | none | 0.886 / 1.13 and the 1.618 minimum are on Carney's page; the two ranges could not be confirmed there |
| 5-0 | AB 1.13–1.618 of XA | BC 1.618–2.24 of AB | **0.50 of BC** | reciprocal AB=CD (Carney) | agrees; Carney's page gives no 1.13 lower limit for AB |
| AB=CD | four points | BC 0.382–0.886 of AB | **CD = AB** | CD is 1.13–2.618 of BC (Carney) | agrees |
| Three Drives | three pushes | corrections 0.618–0.786 | drives 2 and 3 are 1.272–1.618 extensions | none | agrees with TradingView; no originator found |

Origins: H.M. Gartley drew the first shape in *Profits in the Stock Market* (1935, page 222) without Fibonacci numbers.
The 0.618 / 0.786 rule came with Scott Carney's *The Harmonic Trader* (1998). Carney named the Bat (2001), Alternate Bat
(2003), Crab, Deep Crab, Shark and 5-0. The Cypher is credited to Darren Oglesbee (secondary sources only).

## Objective detection rule
`src/edgewise/ta/harmonic.py`, table `SPECS`, tolerance 8% on every ratio.
- `classify([x, a, b, c, d])`: the first pattern whose ratio ranges all fit. This names a **finished** sequence, so it is
  hindsight: D is only a confirmed swing some bars after it happened. The [[IDX Daily Brief]]'s stock charts use it to
  label the last five confirmed swings (drawing only, on Edgewise's own charts).
- `project(x, a, b, c)`: from the first four swings, every pattern still possible and the price `d` that would complete
  it. A pattern is listed only when its two measurements of D agree (the level from XA must also fall inside the
  allowed projection of BC). This is the only form a test without lookahead can use.
- Swings come from fractals (n bars each side), known n bars later.
- AB=CD and Three Drives are in this note but not in the code (four and seven points).

## Parameters
| Name | Default | Notes |
|---|---|---|
| tol | 0.08 | Carney: Gartley B ±3%, Bat B ±5%. A TradingView scanner defaults to 10%. Wider = more patterns, looser fit |
| swing n | 5 | fractal size on the brief's charts and in the test below |

## How the module says to use it
- Do not buy the shape. A pattern matters only once price is in the PRZ **and reacts** (a rejection candle, volume, or a
  small structure change). Entry is healthiest after D shows rejection, not when the line is drawn.
- Watch the **Break Point**: the level that decides whether price reverses or cancels the pattern. A pattern fails when
  price pushes through the PRZ on strong volume with no rejection; do not force a reversal once it has become a
  continuation.
- The stop goes outside the PRZ, not inside its noise. One PRZ, not a string of averaging entries (the Deep Crab warning).
- Strongest when it lines up with a basic pattern at the same place: a double bottom or cup and handle with a bullish
  harmonic, a double top or failed breakout with a bearish one ([[Chart Patterns]]), plus a level
  ([[Support and Resistance]]) and a candle trigger ([[Candlestick Patterns]]).
- Target, as drawn on the module's charts: copy the X-to-D line and move it to the breakout point. For the 5-0 the
  target is drawn straight up from the base, and the rebound "tends to finish fast".
- Three Drives: for an early entry or averaging down after a long fall, or to confirm a breakdown after a sharp rise; the
  module ties it to trend lines ([[Trend Line]]).
- In the deck the word "ratio" is struck through on the cover and the ratio columns of the cheat sheet are covered with
  "learn the structure first". The author treats the shapes as a map of probability, "not a certain signal".

What other sources add: Carney puts the Gartley stop beyond X and the Bat stop at 1.13 of XA. StockCharts gives targets
of 0.62–0.786 of XA from D. The common "0.382 and 0.618 of the last leg" targets come from community pages, not from a
Carney text that could be opened.

## Variants and where schools disagree
- Cypher's C range (1.13 or 1.272 as the lower end). Butterfly's D (1.27 only, or 1.27 to 1.618).
- TradingView's own help gives different inner ratios for the Gartley (C at 0.618–0.786 of AB) than Carney.
- Stop at X, at the far end of the PRZ, or just beyond D.
- Relatives not coded: Alternate AB=CD (CD = 1.27 or 1.618 of AB), "anti" patterns (the reciprocal ratios), Nen Star and
  White/Black Swan (community patterns with no single published source), Wolfe Waves (Bill Wolfe). An AB=CD is the same
  picture as an [[Elliott Wave]] zigzag whose wave C equals wave A.

## Pitfalls
- **The name is hindsight.** The same four swings usually allow several patterns: X=100, A=200, B=138.2, C=180 completes
  a Gartley at 121.4 and, if that fails, a Crab at 38.2 (`tests/test_candles.py`). A chart that shows only finished
  patterns shows only the ones that turned.
- **D is not known until later.** Any backtest that enters "at D" using a confirmed swing has looked ahead by the
  confirmation bars. Use `project()` and the touch of the level.
- With 8% tolerance on four ratios, few sequences qualify (1.6% on IDX daily below), so samples are small and one
  good year can look like an edge.
- Extension patterns (Butterfly, Crab, Deep Crab, Alternate Bat) put D beyond X, where a stop "at X" is already hit.

## Measured (2026-11-25): do the ratios mark where price turns?
`scripts/research/ta_modules/m2_harmonic.py`. No lookahead: when the fourth swing is confirmed, each completion level
is projected; the event is the first later bar that trades there (within 60 bars, before a new swing is confirmed);
entry at the level. Outcome: which comes first within 20 bars, 2 ATR with the pattern or 2 ATR against it. The same
levels on four-swing structures that fit **no** pattern are the comparison.

IDX daily, 2021-11-23 to 2026-11-24, 213 stocks (events on liquid days only). Swings: 5-bar fractals.

Hindsight naming: of 40,661 five-swing sequences, 634 (1.6%) fit one of the nine patterns within 8%: Shark 114, Butterfly 112, Cypher 101, Gartley 94, 5-0 76, Bat 62, Deep Crab 42, Crab 30, Alternate Bat 3.

| By pattern (at its own level) | Events | Turned first | Undecided | Mean move after 10 bars |
|---|---|---|---|---|
| Gartley | 78 | 43.7% | 9% | -1.43% |
| Bat | 47 | 53.7% | 13% | +1.16% |
| Alternate Bat | 2 | too few | | |
| Butterfly | 77 | 60.0% | 9% | +1.54% |
| Crab | 26 | too few | | |
| Deep Crab | 35 | 51.5% | 6% | -2.06% |
| Cypher | 94 | 59.5% | 11% | -1.64% |
| 5-0 | 71 | 49.2% | 14% | +0.78% |
| Shark | 39 | 51.4% | 5% | +0.61% |
| **All pattern levels** | 469 | 53.1% | 10% | -0.24% |
| **All no-pattern levels** | 7,278 | 46.0% | 14% | -0.74% |
| bullish (D is a low), pattern | 240 | 52.7% | 15% | -0.31% |
| bullish (D is a low), no pattern | 3,975 | 44.9% | 19% | -0.96% |
| bearish (D is a high), pattern | 229 | 53.5% | 6% | -0.18% |
| bearish (D is a high), no pattern | 3,303 | 47.2% | 8% | -0.48% |

Pattern minus no-pattern, share that turned first: +7.1 points, standard error 2.9 (clustered by date), from 420 and 6,275 decided events.
- to 2025-05-31: +10.1 points, standard error 3.2, from 282 and 4,264 decided events.
- after 2025-05-31: +0.9 points, standard error 5.8, from 138 and 2,011 decided events.

BINANCE:BTCUSDT, 2019-01-01 to 2026-11-21:
- 4h: Hindsight naming: of 1,802 five-swing sequences, 64 (3.6%) fit one of the nine patterns within 8%: Shark 16, Butterfly 14, Bat 8, Gartley 7, Cypher 7, 5-0 6, Deep Crab 3, Crab 3. Pattern minus no-pattern, share that turned first: +2.3 points, standard error 6.9 (clustered by date), from 58 and 994 decided events.
- 1d: Hindsight naming: of 289 five-swing sequences, 12 (4.2%) fit one of the nine patterns within 8%: Shark 4, Gartley 3, Butterfly 3, Crab 1, Cypher 1. Pattern minus no-pattern, share that turned first: -17.7 points, standard error 12.7 (clustered by date), from 13 and 152 decided events.

Reading it:
- On IDX daily, pattern levels turned first more often than the same levels without a pattern, but the whole gap comes
  from the first period. After May 2025 it is under one point with a standard error of six. An effect that is there in
  one period and gone in the next is not something to trade.
- Even where the turn rate was higher, the mean move 10 bars after a pattern level was negative in the pattern's
  direction for the group as a whole. Gartley, the best-known pattern, turned first in 43.7% of decided cases,
  under the 45.3% of the same 0.786 level with no pattern (`out/harmonic.md`).
- On BTC the samples are too small to say anything (68 and 15 pattern events).
- Costs are not in these numbers. On IDX a round trip is about 1.3% ([[IDX]]), larger than any average move here.

**Verdict:** kept as a drawing and a way to describe structure. Not a signal. No independent, peer-reviewed test of
harmonic patterns was found either (web search, 2026-11-25); the closest paper tests plain Fibonacci retracements and,
by its abstract's snippet only, finds no support for them as a stand-alone rule. See also
[[Fibonacci Retracement]]: pullbacks on BTC 4h do not cluster at Fibonacci ratios.

## Data required
OHLC bars, any market.

## Used by
- [[IDX Daily Brief]] stock charts (label only). No strategy.

## Sources (opened 2026-11-25)
- Carney's pattern pages, read as Internet Archive copies because harmonictrader.com shows a captcha to scripts:
  [Gartley](https://web.archive.org/web/20240618221427/https://harmonictrader.com/harmonic-patterns/gartley-pattern/) ·
  [Bat](https://web.archive.org/web/20240520113849/https://harmonictrader.com/harmonic-patterns/bat-pattern/) ·
  [Alternate Bat](https://web.archive.org/web/20240714044116/https://harmonictrader.com/harmonic-patterns/alternate-bat-pattern/) ·
  [Crab and Deep Crab](https://web.archive.org/web/20240618222214/https://harmonictrader.com/harmonic-patterns/crab-pattern/) ·
  [Shark](https://web.archive.org/web/20240520120738/https://harmonictrader.com/harmonic-patterns/shark-pattern/) ·
  [5-0](https://web.archive.org/web/20240714043512/https://harmonictrader.com/harmonic-patterns/5-0/) ·
  [AB=CD](https://web.archive.org/web/20240423171005/https://harmonictrader.com/harmonic-patterns/abcd-pattern/) ·
  [origins and tolerances](https://web.archive.org/web/20240520131057/https://harmonictrader.com/harmonicpatternorigin/)
- TradingView help: [XABCD](https://www.tradingview.com/support/solutions/43000569909-xabcd-pattern-drawing-tool/) ·
  [Cypher](https://www.tradingview.com/support/solutions/43000791680-cypher-harmonic-pattern-drawing-tool/) ·
  [Three Drives](https://www.tradingview.com/support/solutions/43000570172-three-drives-pattern-drawing-tool/) ·
  [ABCD](https://www.tradingview.com/support/solutions/43000570202-abcd-pattern-drawing-tool/)
- [StockCharts ChartSchool, harmonic patterns](https://chartschool.stockcharts.com/table-of-contents/trading-strategies-and-models/trading-strategies/harmonic-patterns)
- Not opened, so not used: Carney's Butterfly page, the Tsinaslanidis et al. (2021) paper, Babypips, Investopedia.

## In the strategy DSL (2026-11-25)
- `harmonic_zone('bull'|'bear', n)`: a bar trades into the completion zone of any of the nine patterns that the last
  four confirmed swings still allow (`project`), and closes at or above its bottom (bull) or at or below its top (bear).
- `abcd('bull'|'bear', n)`: the same for AB=CD (C retraced 0.382-0.886 of AB; D where CD = 1.0-1.272 x AB).
- Both follow confirmed swings only, so they pass the no-lookahead test. Strategies using them:
  [[IDX Harmonic PRZ Swing]], [[NASDAQ Harmonic PRZ Swing]], [[Crypto Harmonic PRZ]], [[IDX Elliott ABC Pullback]],
  [[IDX Intraday ABCD Reversal]], [[NASDAQ Intraday ABCD Reversal]], [[Crypto ABCD Golden Zone]]. None is tested yet.
