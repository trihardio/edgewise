# Route tree, IDX core lab (written 2026-12-22 before any test)

Parents: 52w v10, Alt v4, Calm v5, unchanged entries and exits, stocks trading Rp 1 bn a day or more (5 bn as a check).
A layer never changes an entry or exit rule. It changes size, adds a unit, picks between signals, blocks entries, or cuts.
Design 2005-2019; choose on odd calendar quarters, check on even. Median of 15 same-day-order seeds.

First a map, no account: every signal as its own trade, then (1) R by state at the signal, (2) for each open trade and each
closed-bar event, the return from the next open to the trade's own exit. (2) prices a pyramid (positive after a 1.4% round
trip means add) and a cut (negative means sell) in one table.

| # | Route | Why new (recall and ledger, 2026-12-22) | Kill rule |
|---|---|---|---|
| S | Size by state or by a walk-forward meta-model, 0.25x to 1x of the 1% | List E item 5: only the filter was tested; I45 sized by stock volatility only | state's R spread has a different sign in odd and even |
| P | Second unit once the trail stands above cost, total risk at the trail at most the original 1% | no average-up test anywhere (grep of vault and scripts); I60, I61 are averaging down | continuation from the add under 2x a round trip (2.8%) in odd or even |
| H | Heat: signal choice by combined rank, open risk measured from the trail, exposure scaled by the account's own volatility | single ranking keys 0 of 70 (round 8), half risk below the equity peak hurts (14.5); combined keys and these two not run | not better than 80% of paired seeds in odd and even |
| B | Breadth break while holding: cut half or all, or block | 14.5 ran the IHSG label exit and a breadth entry filter, not a breadth cut of open trades | continuation after the break not negative in both halves |
| E | Shock: IHSG day of -3%, rupiah week of +1.5%, the stock's own lower-limit day, a halt; block or cut | I72, I39 used these as entries, never as protection | as B |
No dated UMA or suspension notices exist on disk (`data/notations.py` holds today's flags only), so a halt is read from
missing trading days and UMA is not tested unless a free dated source turns up.
At most 60 account versions, all in versions.csv. Pass bar for a layer (BRIEF): Sharpe +0.15, or drawdown down a fifth with
yearly return kept; positive at 2x; and here also the same sign on at least one of the other two parents.
