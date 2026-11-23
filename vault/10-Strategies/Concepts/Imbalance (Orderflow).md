---
type: concept
status: draft
family: Orderflow
aliases: ['Diagonal Imbalance', 'Stacked Imbalance']
detector: none (figure code in scripts/concept_figures.py:footprint)
tags: [concept, orderflow]
source: claude
updated: 2026-11-24
---
# Imbalance (Orderflow)

Not the same thing as the SMC "imbalance", which is a [[Fair Value Gap]].

## Definition
In a [[Footprint]], a price row where one side's aggression overwhelms the other's at the adjacent price. Compared
**diagonally**: buying at price p (lifting the ask) against selling one row lower at p − 1 (hitting the bid). Those two
were the two sides of the same spread at the same moment. **Stacked imbalances** are 3 or more consecutive rows of the
same side in one bar; traders treat the zone as support (buy stack) or resistance (sell stack) on a retest.

## Objective detection rule
- Buy imbalance at row p: `buy[p] ≥ ratio × sell[p − 1]` and `buy[p] ≥ min_size`.
- Sell imbalance at row p: `sell[p] ≥ ratio × buy[p + 1]` and `sell[p] ≥ min_size`.
- Stack: ≥ 3 consecutive rows with the same imbalance type in one bar. Zone = those rows.

## Parameters
| Name | Default | Notes |
|---|---|---|
| ratio | 3.0 | 3:1 is a common default; platforms let you set it (check yours) |
| min_size | median cell volume | stops 0.3 vs 0.1 counting as an imbalance |
| stack | 3 rows | |

## Variants and where schools disagree
Diagonal vs horizontal comparison. Fixed ratio vs volume-scaled thresholds. Whether a stack must hold on the first retest
to count.

## Pitfalls
Depends heavily on row size and ratio. Zero on the opposite side makes any ratio infinite, hence `min_size`. Needs closed
bars for backtests.

## Measured (2026-11-24)
In the 12-minute BTC footprint (2026-11-20 15:05–15:17 UTC, $50 rows): **18 imbalance cells, 1 stacked run** (the
selling stack at 15:15). Outlined cells in the figure:

![[assets/concepts/footprint-btc-1m.png]]

Whether stacked-imbalance zones act as support or resistance is a hypothesis. It needs a backtest on trade data (`data.trades` is planned).

## Data required
Trades with aggressor side.

## Used by
- Not used by a strategy yet.
