---
type: concept
status: draft
family: Orderflow
aliases: ['CVD']
detector: edgewise.ta.library:cvd (OHLCV estimate only)
tags: [concept, orderflow]
source: claude
updated: 2026-11-24
---
# Cumulative Volume Delta (CVD)

## Definition
The running sum of [[Delta]] from an anchor. Rising CVD = aggressive buying has dominated since the anchor. Traders read
it against price: price and CVD moving together is "confirmed"; a **divergence** (price makes a new extreme, CVD does
not) suggests the move is running on fewer aggressive orders, or that passive orders are absorbing them.

## Objective detection rule
- `CVD_t = Σ delta_i` for bars i from the anchor to t (reset at each anchor: session, day, week, or a swing).
- **Bearish divergence:** a confirmed swing high (fractal n) above the previous confirmed swing high, while CVD at the new
  swing is below CVD at the previous one. Bullish mirrors it.
- Edgewise: `cvd()` = cumulative estimate; `cvd(n)` = rolling n-bar sum (avoids drift).

## Parameters
| Name | Default | Notes |
|---|---|---|
| anchor | session (UTC day for crypto) | none = since the data starts, which drifts |
| n (swing) | 3 | swing confirmation bars for divergence |
| n (rolling) | 0 | `cvd(n)` sums the last n bars instead of all |

## Variants and where schools disagree
- Continuous CVD vs session-reset CVD. Spot CVD vs perp CVD: a rally on perp buying with flat spot CVD is read as
  leverage-driven (weaker); this is a trader heuristic, untested here.
- Some read the CVD *slope*, others only divergences at swings.

## Pitfalls
- **Levels drift. Don't compare CVD levels across weeks.** Measured: over 25,368 hourly bars, the per-bar estimate
  tracks real delta with r = 0.425, yet the two *cumulative* lines correlate at **−0.779**. Small per-bar biases add up to
  opposite trends. Within one day the two CVDs correlated 0.966. Use changes over a window, or divergences at swings.
- Divergence needs a confirmed swing: it is known n bars after the swing, never at it.
- Estimated CVD (`cvd()` from OHLCV) is not real CVD. Label it.

![[assets/concepts/delta-real-vs-estimate.png]]
*2026-11-20: both CVDs fall with the 15:00 UTC selloff, then part ways after 19:00 UTC. The estimate turned up while real
aggressive selling continued.*

## Data required
Same as [[Delta]].

## Used by
- Not used by a strategy yet. [[Orderflow]] lists CVD divergence at an FVG/OB as a confirmation layer.
