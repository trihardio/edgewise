---
type: concept
status: draft
family: Quant
aliases: ['VIX decomposition', 'Sticky strike', 'Sticky delta', 'Parallel shift', 'Skew gradient', 'Convexity demand']
detector: none (needs SPX option surfaces by strike each day; not in Edgewise's free data)
tags: [concept, quant, volatility, options]
source: claude
updated: 2026-11-25
---
# VIX Decomposition

## Definition
Cboe's heuristic (E. Tom, "The VIX Index Decomposition", 2025-08-01) that splits a day's VIX change into six parts,
measured on a 30-day SPX skew interpolated in variance space from the two VIX expiries:

| # | Factor | Part of the skew | What it says |
|---|---|---|---|
| 1 | Expected move per **sticky strike** | belly (40–50Δ) | the VIX move already priced: ATM vol slides along yesterday's skew as spot moves |
| 2 | **Parallel shift** | whole surface | a wholesale bid (or offer) for all options: new uncertainty |
| 3 | Put skew gradient | shoulder (15–45Δ puts) | demand for liquid hedges beyond the parallel shift |
| 4 | Call skew gradient | shoulder (15–45Δ calls) | demand for upside |
| 5 | Downside convexity | wings (1–15Δ puts) | tail-hedge demand; also new low strikes entering the calc ("accordion") |
| 6 | Upside convexity | wings (1–15Δ calls) | levered upside / performance chasing |

## Worked numbers (from the paper)
Aug 2 → Aug 5, 2024 (yen-carry unwind; SPX −3%, VIX 23.39 → 38.57):
sticky strike: SPX 5,346 → 5,186, ATM vol 18.99 → 21.55 on the old skew = **+2.57**; parallel shift at the 5,185 strike
28.85 − 21.55 = **+7.29**; 30Δ put (4,960) rose 8.95, minus 7.29 = 1.66 excess. Totals:

| Factor | Yen-carry unwind | Liberation Day (Apr 4, 2025) |
|---|---|---|
| Sticky strike | 2.57 | 9.23 |
| Parallel shift | 7.29 | 9.04 |
| Call skew gradient | −2.56 | 2.00 |
| Put skew gradient | 4.77 | 0.81 |
| Upside convexity | −3.11 | 1.59 |
| Downside convexity | 6.22 | 1.13 |
| **Net VIX change** | **15.18** | **23.80** |

Same-size VIX spikes, opposite positioning: Aug 2024 was bearish (puts and tail puts bid, calls sold to fund them);
Liberation Day had a bid for upside calls and call wings. The S&P then rallied +7% in 2 days and +14% in 30 days.

## Measured facts in the paper (Cboe data)
- Sticky strike explains ~85–87% of small (<1 pt) VIX moves at every VIX level, but only 17–36% of 10+ pt moves.
- Parallel upshifts explain ≥50% of the move in 100% of cases where the VIX rose 3–5 pts from below 15, and of all
  5+ pt rises from 15+.
- Positive spot/vol co-movement happens almost only on small moves (<3 pts) and is almost always a parallel shift
  (Derman's "sticky delta" regime).

## Objective detection rule
Not reproducible with Edgewise's free data: it needs the full SPX smile by strike for two dates. Yahoo has no live
two-sided SPX quotes (checked 2026-11-24, see `quant/vol.py`). Cboe announced (2025-08) a free daily web tool "this
Fall"; the post read on 2026-11-25 does not confirm it launched. Use it when it exists; do not fake it.
Proxy Edgewise *can* compute: VIX change vs the sticky-strike expectation (ATM vol change implied by the S&P move);
a large residual means a shift in demand, not just spot movement.

## Pitfalls
Heuristic, ordered decomposition: changing the order of factors changes their sizes. One day's attribution says who
paid up, not what happens next (one case study is not a backtest).

## Used by
[[VIX]], [[Itô's Lemma]], [[Gamma Exposure (GEX)]].

## Sources
Cboe Volatility Insights, "The VIX Index Decomposition", 2025-08-01 (PDF provided by Rassam; web post read
2026-11-25).

## Connections (2026-11-27)
- **Wings are the tails:** the downside-convexity factor is the price of far puts, the part of the surface that prices fat tails. See [[Fat Tails and Jarque-Bera]].
- **One case is not a test:** two worked days are an illustration. A rule built from them would need the checks in [[Deflated Sharpe Ratio and Backtest Overfitting]].
- **Related:** [[Gamma Exposure (GEX)]] is another dealer-positioning view from the same option surface.
- **Use:** context for US index reads (who paid up). Status: not reproducible on free data and not measured. It cannot back or veto a trade. No IDX use.
