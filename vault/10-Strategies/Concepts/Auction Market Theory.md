---
type: concept
status: draft
family: Orderflow
aliases: ['AMT', 'Balance and Imbalance', 'Acceptance', 'Rejection', '80% Rule']
detector: none
tags: [concept, orderflow, amt]
source: claude
updated: 2026-11-24
---
# Auction Market Theory (AMT)

## Definition
A market is a continuous two-way auction whose job is to facilitate trade. Price moves to find the level where both sides
keep trading; when it finds one, it rotates around it; when the level stops working, it moves to search for a new one.
Associated with Steidlmayer and Dalton (*Mind Over Markets*). Their summary: price advertises opportunity, time regulates
it, and volume measures whether the advertised opportunity was accepted.

Core ideas:
- **Balance:** two-sided rotation inside a value area. Responsive traders sell the top and buy the bottom.
- **Imbalance:** initiative traders push price out of value to search for new value: a trend.
- **Acceptance vs rejection:** time and volume building at new prices = acceptance (value is moving). A fast move back,
  single prints, tails = rejection.
- **Value migration:** value areas that move up day after day = an uptrend in auction terms, even with red candles.

## Objective detection rule (draft)
Using yesterday's value area (VAL_y, VAH_y) from [[Volume Profile]] or [[Market Profile]]:
- **Balance day:** today's value area overlaps yesterday's by ≥ 50%.
- **Imbalance / acceptance up:** ≥ 2 consecutive 30-minute periods close above VAH_y. Mirror for down.
- **Rejection:** price trades beyond VAH_y and closes back inside within 1 period, leaving a tail (single prints).
- **The "80% rule"** (popular Market Profile heuristic): if price opens outside yesterday's value area and then closes two
  consecutive 30-minute periods back inside it, it tends to cross the whole value area. The 80% figure is folklore.
  **Unverified; Edgewise has not tested it.** It is a clean, testable rule.

## Parameters
| Name | Default | Notes |
|---|---|---|
| value source | volume profile, 70% | or TPO |
| acceptance | 2 periods of 30 min | |
| overlap for balance | 50% | |

## Variants and where schools disagree
TPO-based vs volume-based value. Thresholds for acceptance (1 vs 2 periods, or an hour). Dalton's open types (open-drive,
open-test-drive, open-rejection-reverse, open-auction) add a read of the first minutes; no single numeric definition was
found.

## Pitfalls
- All value levels are from *closed* sessions or the developing profile (no lookahead).
- AMT was built on futures with real sessions. On 24/7 crypto the "session" and "open" are conventions; on IDX, mind the
  lunch break.
- Narrative risk: AMT explains every move after the fact. Only the computable rules above are tradable.

## How it connects
AMT is the frame; [[Volume Profile]], [[Market Profile]], [[VWAP]] give the levels; [[Delta]], [[Absorption]],
[[Exhaustion]] give the confirmation. That stack is what the [[Orochi Framework]] says it uses.

## Data required
OHLCV (30-minute or finer); trades for the orderflow layer.

## Used by
- Not used by a strategy yet. First candidate to test: the 80% rule on US index ETFs (RTH) and BTC.
