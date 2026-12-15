---
type: concept
status: draft
family: ICT
aliases: ['AMD', 'PO3', 'Accumulation Manipulation Distribution', 'Judas Swing']
detector: none (measurement in scripts/concept_figures.py:amd)
tags: [concept, ict]
source: claude
updated: 2026-12-13
---
# Power of Three (AMD)

## Definition
ICT's template for how a period's candle (day, week) forms, in three phases:
1. **Accumulation:** price ranges near the period's open.
2. **Manipulation:** a false move against the real direction, beyond the open, taking stops (the **Judas swing**, a
   [[Liquidity Sweep]]).
3. **Distribution:** the expansion in the real direction into the close.
A bullish day: open → an early drop below the open → the low → a rally to the high → close near the high. The common
session mapping for FX and index futures: Asia accumulates, London manipulates, New York distributes. Sources call this
a tendency, not a schedule, and say the pattern does not show up cleanly every day (LuxAlgo library, TradingView
education posts, read 2026-11-24).

## Objective detection rule
- Period: New York midnight to midnight (ICT's day), open = the 00:00 New York price ([[Opening Prices]]).
- **Up day:** close > open. **AMD shape:** the day's low is made before its high.
- **Manipulation depth:** (open − low) / (high − low).
- A tradable version (draft): with an HTF bullish bias, after a drop below the midnight open during a [[Kill Zones]]
  window, wait for an [[Market Structure Shift]] up and enter on the first [[Fair Value Gap]]; stop under the
  manipulation low.

## Parameters
| Name | Default | Notes |
|---|---|---|
| period | NY day | weekly version uses the Sunday open |
| bias | HTF structure | without bias, manipulation and distribution look the same |

## Variants and where schools disagree
Daily vs weekly vs session (intraday) Power of Three. Whether the manipulation must sweep a named liquidity pool or just
cross the open.

## Pitfalls
- You only know which move was "manipulation" after the day ends. Labelling it live needs the bias filter, a structure
  shift and a stop.
- **The shape alone is not evidence**, see below.

## Measured (2026-11-24): is the AMD shape more common than chance?
BINANCE:BTCUSDT 1h, New York days 2023-12-31 → 2026-11-22, hourly closes. Baseline: the same days with their hourly
returns shuffled, which keeps each day's moves but drops their order (50 shuffles per day).

| | Real days | Shuffled |
|---|---|---|
| Up days | 535 | same days |
| Low made before the high | **89.5%** | **89.9%** |
| Median dip below the open, share of the day's range | 0.137 | 0.163 |

On BTC, "the low came first on up days" happens as often as random ordering produces it. The real dips are slightly
*shallower* than chance. AMD describes the shape of most up days, but the shape is not an edge by itself. Any edge must
come from *where* the manipulation happens (a liquidity pool, a kill zone) plus the trigger. Test that, not the shape.

## Data required
OHLCV (1h or finer), New York time.

## Used by
- [[ICT Silver Bullet]] and [[ICT Sweep CISD POI]] use the sweep-then-shift idea it describes.
- [[LIT AMD Inducement]] (2026-12-13): the LIT reading of AMD (inducement re-sweep in the distribution leg), tested
  on NQ, forex and crypto 1m; no version passes ([[2026-12-13 LIT AMD research]]).
