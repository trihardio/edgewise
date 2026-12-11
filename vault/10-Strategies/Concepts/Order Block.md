---
type: concept
status: draft
family: ICT
aliases: ['OB']
detector: edgewise.ta.zones:in_ob_bull / in_ob_bear, breaker_bull / breaker_bear
tags: [concept, ict]
source: claude
updated: 2026-12-10
---
# Order Block

## Definition
The last opposite-close candle before a displacement that breaks structure; price often returns to it before continuing.

## Objective detection rule
At a bullish break of structure (`bos_up(n)`: close crosses above the last confirmed swing high), look back up to `lookback` bars for the last down-close candle (close < open). Zone = that candle's high..low, known at the break bar. `in_ob_bull` is true on later bars whose low ≤ zone high and close ≥ zone low, until a close below the zone low invalidates it or `max_age` bars pass. Bearish mirrors it.

## Parameters
| Name | Default | Notes |
|---|---|---|
| n | 3 | swing confirmation bars for the BOS |
| lookback | 10 | bars searched before the break |
| max_age | 50 | bars the zone stays valid |

## Variants and where schools disagree
Zone = full candle range (Edgewise) vs body only (open..low) vs the 50% 'mean threshold'. Some require the OB to have swept liquidity, or to leave an FVG.

## Pitfalls
Swing confirmation lag: the BOS is only known n bars after the swing; the zone is usable from the bar after the break. Multiple OBs per leg: Edgewise keeps the most recent only. No lookahead: covered by `tests/test_strategy_engine.py::test_every_function_is_causal`.

## Breaker block (added 2026-12-10)
An order block that failed: a bar closes through its far side, and the zone flips to the other role. A bearish block
closed above becomes a **bullish breaker** (support); a bullish block closed below becomes a **bearish breaker**
(resistance). `breaker_bull(n, lookback, max_age)` / `breaker_bear(...)` use the same block as `in_ob_bear` / `in_ob_bull`;
a block still unbroken `max_age` bars after its break is dropped. True on bars after the flip that trade back into the
zone from the new side and close back on that side, until a close through the zone or `max_age` bars. The flip is known at
the closing bar; the zone is touchable from the next bar. Many ICT teachings also ask for a shift in market structure after
the flip: Edgewise tests only the close through the block. No edge is measured yet (status: draft, `(unverified)`).

## Data required
OHLC bars (any timeframe). Measured frequency: 12.9% of bars (bull) on BTC 1h 2025.


## Used by
- Not used by a strategy yet.

## In the app (2026-11-27)
The Chart's **Smart Money Concepts** (after LuxAlgo, CC BY-NC-SA 4.0) draws internal and swing BOS/CHoCH, order blocks, equal highs/lows and strong/weak highs/lows with Rassam's inputs. On BYBIT:ETHUSDT.P 1D it reproduces 139 of LuxAlgo's 141 labels on the same bars. Swings are confirmed `size` bars later, so labels appear back at the swing: never use the label's bar as a signal bar. D-089.
