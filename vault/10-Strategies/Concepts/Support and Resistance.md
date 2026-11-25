---
type: concept
status: draft
family: Classical
aliases: ['S/R', 'SR']
detector: edgewise.ta.zones:support / resistance / near_support / near_resistance
tags: [concept, classical]
source: claude
updated: 2026-11-25
---
# Support and Resistance

## Definition
Price levels where price has turned more than once; support below price, resistance above.

## Objective detection rule
Every confirmed swing high and low (pivots of `n` bars each side, known n bars later) is merged into a level when within tol × ATR14 of it (the level moves to the average); otherwise it starts a new level. A level qualifies with ≥ `touches` pivots. `support` = nearest qualifying level at or below the close; `resistance` = nearest at or above. `near_support`: low ≤ support + tol×ATR and close ≥ support − tol×ATR.

## Parameters
| Name | Default | Notes |
|---|---|---|
| n | 10 | pivot size; bigger = major levels |
| tol | 0.15 | band half-width in ATRs |
| touches | 3 | pivots needed |

## Variants and where schools disagree
Horizontal levels (Edgewise) vs zones vs trendlines; wick vs close touches; round numbers and prior-day high/low (`pdh`, `pdl`) as levels.

## Pitfalls
Looser settings (n=5, 2 touches) put a level next to price on ~50% of BTC 1h bars, which makes it meaningless; the defaults give ~11%. No lookahead: covered by `tests/test_strategy_engine.py::test_every_function_is_causal`.

## Data required
OHLC bars (any timeframe). Measured frequency: near_support 10.6% of bars on BTC 1h 2025.


## Added 2026-11-25: the CreepyStocks Part I module and outside evidence
From "Mengenal Tools Teknikal" (given by Rassam on 2026-11-25):
- **Support** is a price where buying interest is strong enough to stop or turn a fall; **resistance** is where selling
  pressure stops or turns a rise. Both are areas where supply and demand balance, and price loops between them. Its
  example: a fall from 150 to 120, a bounce to 130, another fall that turns at 120 makes 120 support; two failures at
  150 make 150 resistance.
- Mark them with a **horizontal line** at prices touched again and again, at round numbers (1,000, 1,500) and at your own
  buy or sell targets. Its ADHI example: support near 218 (tested several times, not broken), resistance near 294 (the
  earlier peak), price at 224.
- Three ways to **compute** a level instead of reading it: the pivot formula and ATR levels ([[Pivot Points]]), and the
  line y = m·x + b ([[Trend Line]]).
- A candle pattern at a tested level is the module's best entry ([[Candlestick Patterns]]).

Measured here: classical pivot levels reject no more often than dummy levels a quarter-range away ([[Pivot Points]]),
and the seven bullish reversal candles did **worse** at `near_support` than away from it on IDX daily
([[Candlestick Patterns]]).

Outside evidence (abstracts and summaries read 2026-11-25):
- Osler (2000, New York Fed): support and resistance levels published by six FX firms "help to predict intraday trend
  interruptions", with power that "varies across the exchange rates and firms"
  ([source](https://www.newyorkfed.org/research/epr/00v06n2/0007osle.html)).
- Osler (2003): take-profit orders cluster at round numbers and stop-loss orders just beyond them, which would explain
  both a turn at a round level and a fast move once it breaks
  ([source](https://econpapers.repec.org/article/blajfinan/v_3a58_3ay_3a2003_3ai_3a5_3ap_3a1791-1819.htm)).
- Kavajecz and Odders-White (2004): support and resistance "coincide with peaks in depth on the limit order book"
  ([source](https://econpapers.repec.org/RePEc:oup:rfinst:v:17:y:2004:i:4:p:1043-1071)).
- Harris (1991) and Bhattacharya, Holden and Jacobsen (2012): stock prices and order flow cluster around round numbers.
  That is clustering, not proof that a level holds.
So the idea has a mechanism (resting orders) and intraday FX evidence. It has not shown a tradable edge on daily IDX
bars in Edgewise's tests.

## Used by
- Not used by a strategy yet.
