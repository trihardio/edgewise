---
type: concept
status: draft
family: Orderflow
aliases: ['Volume-Weighted Average Price', 'Anchored VWAP', 'AVWAP']
detector: edgewise.ta.library:anchored_vwap (DSL avwap("D"|"W"|"M")); rolling vwap(n)
tags: [concept, orderflow]
source: claude
updated: 2026-11-24
---
# VWAP

## Definition
The average price paid per unit traded since an anchor, weighting each price by its volume:

  VWAP_t = Σ (P_i × V_i) / Σ V_i, over bars i from the anchor to t, with P = typical price (H + L + C) / 3 on bars.

It is the market's average entry for the period. Institutions use it as an execution benchmark (VWAP as a cost
benchmark goes back to Berkowitz, Logue & Noser, *Journal of Finance* 1988). Traders use it as intraday fair value and as a
trend filter: above VWAP, the average buyer since the anchor is in profit.

**Bands:** the volume-weighted standard deviation around it,
  σ_t = √( Σ V_i (P_i − VWAP_t)² / Σ V_i ) = √( Σ V_i P_i² / Σ V_i − VWAP_t² ),
  drawn at VWAP ± kσ (k = 1, 2, 3).

**Anchored VWAP:** the same formula started from an event: a swing low, a gap, earnings, a listing day.

## Objective detection rule
- `avwap("D")` resets at 00:00 UTC each day ("W", "M" for week and month). `vwap(n)` is a rolling n-bar VWAP.
- Bands: σ_t as above (not coded yet; the figure code computes them).
- Common rules to test: close above/below VWAP as a bias filter; first touch of VWAP after a trend leg; a ±2σ band touch as
  stretched (mean-reversion) vs a walk along the band (trend).

## Parameters
| Name | Default | Notes |
|---|---|---|
| anchor | day (UTC for crypto) | US: 09:30 New York; IDX: session open Asia/Jakarta |
| price | typical price | trade-level VWAP is exact; bars approximate it |
| k | 1, 2 | band multiples |

## Variants and where schools disagree
Session vs anchored vs rolling. σ bands vs percentage bands. Some anchor crypto at the New York open, not 00:00 UTC.

## Pitfalls
- Early in the session σ is tiny, so the bands are meaningless for the first bars.
- The anchor choice for 24/7 crypto is arbitrary; say which one.
- `vwap(n)` (rolling) and `avwap()` (anchored) are different indicators with the same name on many platforms.

## Measured (2026-11-20, BINANCE:BTCUSDT, 1m bars, 00:00 UTC anchor)
Closing VWAP 60,091.2, σ 1,417.8. Close 58,951.51 = **−0.80σ**. Of the day's 1,440 one-minute closes, **57.6%** sat inside
±1σ of the developing VWAP and **95.2%** inside ±2σ.

![[assets/concepts/session-profile-btc.png]]

## Data required
OHLCV, all markets.

## Used by
- Not used by a strategy yet.
