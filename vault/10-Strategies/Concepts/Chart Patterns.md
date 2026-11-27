---
type: concept
status: draft
family: Classical
aliases: ['Classical Patterns', 'Double Top', 'Double Bottom', 'Head and Shoulders', 'Cup and Handle', 'Triangle', 'Flag', 'Rectangle']
detector: none (not coded)
tags: [concept, classical, pattern]
source: claude
updated: 2026-11-25
---
# Chart Patterns

## Definition
Shapes that swings draw over weeks or months, read as a pause or a turn in the trend. The CreepyStocks modules call
these the "basic patterns" (their Part II, which Rassam has not given yet). Parts III and the harmonic module lean on
four of them, so they are noted here from outside sources (web, 2026-11-25).

The modules' rule for how the pieces fit: **the chart pattern says where a move will happen; the candle says when to
act.** A pattern, a candle trigger and a tested level together are the "A+" setup.

| Pattern | The module's trigger (Part III) | Entry and stop as the module gives them |
|---|---|---|
| Cup and handle | bullish engulfing or marubozu closing above the cup's rim | enter the open after the trigger; stop under the handle's low |
| Double top | bearish engulfing or shooting star at the second top | enter on a close under the neckline; stop above the second top |
| Ascending triangle | green marubozu or three white soldiers closing above the flat top | enter the next open; stop under the last higher low |
| Head and shoulders | bearish engulfing or evening star at the right shoulder | enter on the neckline break with a strong bearish candle; stop above the right shoulder |

Its worked example is PTRO (2025): doji and spinning tops at the cup's base near 1,850, tweezer bottoms in the handle
between 3,300 and 4,500, then a green marubozu through the rim at 4,560 on high volume, read as reward-to-risk 1:6.
One hand-picked chart is an illustration, not evidence. Candle names: [[Candlestick Patterns]].

## Objective detection rule
Not coded. The best published objective definitions are Lo, Mamaysky and Wang (2000), who smooth prices with a kernel
regression over 38-day windows and define each pattern on five consecutive local extremes E1..E5:

| Pattern | Their conditions (as read from the paper's text) |
|---|---|
| Head and shoulders | E1 a high; the middle peak E3 higher than E1 and E5; E1 and E5 within 1.5% of their average; E2 and E4 within 1.5% of their average |
| Inverse head and shoulders | the mirror, E1 a low |
| Broadening top | E1 a high, rising highs (E1 < E3 < E5) and falling lows (E2 > E4) |
| Rectangle | tops within 0.75% of their average, bottoms within 0.75% of theirs, lowest top above highest bottom |
| Double top / bottom | the two extremes within 1.5% of their average and at least 22 trading days apart |
| Triangle | defined in the paper; the exact inequalities could not be read from the scanned text |

Check these lines against the PDF before coding them: the copy read was an OCR layer.

A cup with handle has no formula of this kind. As described: introduced by William O'Neil (1988); cup 7 to 65 weeks
(Bulkowski) or 1 to 6 months (Fidelity); handle at least a week, in the upper half of the cup, retracing up to a third
of the cup's advance (Fidelity); breakout on higher volume.

## Parameters
None in code. If coded: the smoothing window, the equality bands (1.5%, 0.75%), the minimum spacing (22 days).

## Measured-move targets (Edwards and Magee, as quoted)
| Pattern | Target |
|---|---|
| Double top / bottom | the height from the peak to the low between (bottom: from the low to the rally's high), projected from the breakout |
| Head and shoulders | the distance from the head to the neckline, projected from the neckline break |
| Triangle | the widest part of the triangle, added to the breakout |
| Rectangle | the rectangle's height, added to the breakout |
| Flag | "the leg in equals the leg out" (the flagpole) |
| Cup with handle | cup depth from the right rim, added to the buy point, "only as a guideline" (Fidelity) |

## Variants and where schools disagree
- Confirmation: Bulkowski reports that trading a top before it confirms succeeds 35% to 37% of the time in a bull
  market, a bottom 56% to 57%. So "wait for the neckline" matters more for tops.
- Handle depth: Fidelity says up to one third; Wikipedia says 30% to 50%.
- Where a harmonic pattern completes at the same place as one of these, the harmonic module counts it as two
  confirmations ([[Harmonic Patterns]]).

## Evidence
- **Lo, Mamaysky and Wang (2000)**, US stocks 1962 to 1996: "several technical indicators do provide incremental
  information and may have some practical value", "especially for Nasdaq stocks", and this "does not necessarily imply
  that technical analysis can be used to generate 'excess' trading profits".
- **Chang and Osler (1999)**, head and shoulders in daily FX, 1973 to 1994: "the rule is profitable, but not efficient,
  since it is dominated by simpler trading rules".
- **Savin, Weller and Zvingelis (2007)**, head and shoulders in S&P 500 and Russell 2000 stocks, 1990 to 1999: "little
  or no support for the profitability of a stand-alone trading strategy", yet "strong evidence that the pattern had
  power to predict excess returns" of 5 to 7% a year.
- **Bulkowski's tables** (thepatternsite.com; one author, self-published, not replicated; "failure" = the move after
  the breakout is under 5%; bull markets only; his pages call the trades "perfect trades", a term whose definition was
  not checked):

| Pattern | Failure rate | Average move | Trades |
|---|---|---|---|
| Cup with handle | 5% | +54% | 913 |
| Double bottom (Eve and Eve) | 12% | +50% | 952 |
| Double bottom (Adam and Adam) | 16% | +39% | 1,154 |
| Head and shoulders bottom | 11% | +45% | 3,197 |
| Ascending triangle, upward breakout | 17% | +43% | more than 1,400 |
| Double top (Adam and Adam) | 25% | −15% | 1,114 |
| Head and shoulders top | 19% | −16% | more than 2,800 |

Treat these as best cases, not as win rates. What they do show is the ordering: bottoms ran further than tops fell.
The market is very likely US stocks, though the lines read did not say so.

## Added 2026-11-26: how six paid reports draw and trade patterns
Read from the PDFs in [[Analyst Report Playbook]] (charts for RAJA, MEDC, AGII, MAPA, GJTL, WIFI, BUMI, DSSA, INOV, VIVA).
- **Triangle and falling-line breaks** (RAJA, AGII): the entry is the pullback to the broken line, not the break. The
  stop sits under the rising line or the base. The target is a Fibonacci extension or the prior high, drawn as an
  arrow with a percentage and a number of days.
- **Rising channel** (MEDC, MAPA, WIFI): buy near the lower line. MEDC's chart drew both paths, up 39% and down 11%:
  a fork, which is more honest than one arrow.
- **Inverse head and shoulders** (DSSA): higher lows into a neckline at 1,130, measured move of about 13% to 1,280,
  add on the breakout, stop on a close under the right shoulder.
- **Fakeout and hammer at a zone** (BUMI): a dip under the 168-173 zone that closed back inside it.
- **What happened** ([[2026-11-26 Scorecard of the reference reports' calls]]): of the eight scored calls, none
  reached its first target inside its own horizon and five were stopped out; both October 2026 pattern calls (BUMI,
  DSSA) were stopped within days. Four of the five May 2024 targets were reached later, three only after the stop.
  Eight calls cannot grade a pattern. They do show that a well-drawn pattern is not evidence, which is what the
  measured tables in this note say with far more data.
- **How to use them here:** as the two memos do: a level table that says where the thesis is wrong, with
  [[Market Breadth]] deciding whether a long entry is worth taking at all.

## Pitfalls
- Recognising a pattern by eye is hindsight: the cup is obvious after the breakout. A detector must fix the shape using
  only confirmed swings, and will find many more failed shapes than a textbook shows.
- IDX is long-only for most accounts, so the bearish patterns are exit signals at most.
- Not measured in Edgewise. Nothing above has been tested on IDX or crypto data here.

## Data required
OHLCV, daily or weekly bars.

## Used by
- Nothing yet. A detector would start from the Lo, Mamaysky and Wang definitions on confirmed swings
  (`ta/structure.py`), with a causality test, before any strategy uses it.

## Sources (opened 2026-11-25)
- [Lo, Mamaysky and Wang, NBER working paper 7613](https://www.nber.org/system/files/working_papers/w7613/w7613.pdf)
- [Chang and Osler 1999](https://ideas.repec.org/a/ecj/econjl/v109y1999i458p636-61.html) ·
  [Savin, Weller and Zvingelis 2007](https://ideas.repec.org/a/oup/jfinec/v5yi2p243-265.html) (abstracts)
- Bulkowski: [cup](https://www.thepatternsite.com/cup.html) · [double bottoms](https://www.thepatternsite.com/eedb.html) ·
  [head and shoulders top](https://www.thepatternsite.com/hst.html) · [bottom](https://www.thepatternsite.com/hsb.html) ·
  [ascending triangle](https://www.thepatternsite.com/at.html) · [confirmation](https://www.thepatternsite.com/Confirmation.html)
- [Fidelity, cup with handle](https://www.fidelity.com/learning-center/trading-investing/technical-analysis/technical-indicator-guide/cup-with-handle) ·
  [StockCharts, cup with handle](https://chartschool.stockcharts.com/table-of-contents/chart-analysis/chart-patterns/cup-with-handle)
- Not opened: O'Neil's own book (the often-quoted 12 to 33% cup depth is unconfirmed).
