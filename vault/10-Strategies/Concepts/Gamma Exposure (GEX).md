---
type: concept
status: draft
family: Quant
aliases: ['GEX', 'Gamma exposure', 'Dealer gamma', 'Zero gamma', 'Gamma flip', 'Call wall', 'Put wall', 'Net premium flow']
detector: edgewise.quant.gex (Quant → Volatility → Dealer gamma)
tags: [concept, quant, options, orderflow, us]
source: claude
updated: 2026-11-25
---
# Gamma Exposure (GEX)

## Definition
An estimate of how much stock or futures option dealers must buy or sell to stay delta-hedged as the price moves.
From [[Itô's Lemma]]: a hedged option book's delta changes by Γ·dS, so for every 1-point move a dealer re-trades
Γ × OI × 100 shares per strike. SqueezeMetrics ("Gamma Exposure", 2016, rev. Dec 2017):

  **GEX(strike) = Γ · OI · 100 for calls, Γ · OI · (−100) for puts**, summed over every strike and expiry
  (in dollars for SPX). Edgewise shows **$ per 1% move** = Γ·OI·100·S·(0.01·S).

- **Positive total:** dealers are long gamma: they sell rallies and buy dips, which damps moves.
- **Negative total:** dealers are short gamma: they sell into falls and buy into rises, which widens moves.
- **Zero gamma ("flip"):** the spot level where the total changes sign, found by recomputing every gamma at
  hypothetical spots (`gex.zero_gamma`).
- **Call wall / put wall:** the strikes with the largest call / put GEX. Vendors call them ceiling / floor.

## The assumption everything rests on
Open interest has no side. GEX assumes **investors sell calls (overwriting, collars) and buy puts (protection), so
dealers are long calls and short puts** (SqueezeMetrics, assumptions 1–4: all options go through delta-hedgers, and
hedges are exact). SpotGamma calls it "a simplifying inventory convention, not a rule of option mathematics"; when
customers buy calls in size (meme rallies, Liberation Day's upside bid in [[VIX Decomposition]]) the call sign is
wrong. OI is also yesterday's: 0DTE flow opened and closed within the day is invisible.

## What the evidence says (researched 2026-11-25, not taken from the video)
| Source | Finding | Weight |
|---|---|---|
| SqueezeMetrics 2017 (vendor) | 1-day SPX σ after the lowest two VIX quartiles: 0.51% vs 0.66%; after the highest two GEX quartiles: 0.55% vs 0.85%. "GEX distinguishes regimes the VIX cannot." | Vendor; no sample size or test stated |
| Ni, Pearson, Poteshman & White, *RFS* 2021 | Net purchased gamma of likely delta-hedgers is negatively related to stock volatility; the published version also links it to the probability of large moves. | Peer-reviewed; uses *signed* (non-public) positions, not the OI assumption |
| Ni, Pearson & Poteshman 2005 | Optioned stocks cluster at strike prices on expiry days ("pinning"). | Peer-reviewed; expiry-day effect |
| Baltussen, Da, Lammers & Martens, *JFE* 2021 | Market intraday momentum (last 30 min follows the day) exists when dealer gamma is negative and grows as it gets more negative; none on positive days. Reverses over the following days. | Peer-reviewed; 60+ futures, 1974–2020 |
| Barbon & Buraschi, "Gamma Fragility" | Negative gamma × illiquidity → momentum and more flash crashes; positive → reversal. | Working paper |
| Dim, Eraker & Vilkov 2024 (via a secondary write-up) | Higher 0DTE gamma goes with *lower* realised vol; no evidence 0DTE gamma raises index vol. | Not read in full |
| Cboe (interested party) | SPX 0DTE customer flow is balanced; net dealer gamma ≤ 0.2% of daily SPX liquidity. | Exchange research |

Net: the *mechanism* (dealer gamma sign changes how moves extend or revert, especially late in the day and around
expiry) has real support. **Specific levels** (walls, flip) are vendor heuristics: definitions differ (SpotGamma's
"Volatility Trigger" sits above its zero gamma) and none of the sources found publishes a validation of them.

## The video framework, checked
Rassam's clip: "GEX levels are support/resistance; trade from the biggest OI levels on QQQ and NDX; read market
makers' lean from net premium flow; go with the flow; confirm with aggression (CME NQ orderflow)." Its own slide says
"GEX alone ≠ consistency/edge".
1. **Levels = support/resistance.** Partly supported: pinning on expiry, and damping in positive gamma. Not
   supported as a standalone signal; walls move daily as OI changes. Edgewise shows the walls, the flip and the five
   largest OI strikes as *context*.
2. **"Net premium flow shows which side market makers lean."** Wrong as worded: net premium flow (premium bought at the
   ask minus sold at the bid) is the *customers'* aggression; dealers take the other side. Research: signed option
   flow predicts *single-stock* returns (Pan & Poteshman 2006, with non-public signed data). For *index* options, net
   buying did not predict returns (per the search summary of that literature, not verified in the paper), and Chen,
   Joslin & Ni found the public net buy-to-open measure works **contrarian** at a 3-month horizon (−1σ in PNBO →
   +3.4% market excess return). "Go with the flow" at the index level is unproven. Data: trade-level options flow
   with aggressor side (OPRA via Unusual Whales and similar) is paid; there is no free substitute that carries the
   side, so Edgewise does not fake one.
3. **Confirm with aggression.** That is footprint/delta work: [[Cumulative Volume Delta]], [[Absorption]],
   [[Imbalance (Orderflow)]]. CME NQ tick data is paid; the same tools run on free crypto trades.
4. The framework's context list (Macro, [[Auction Market Theory]], [[Pivot Points]], GEX, VIX) is a sensible
   *checklist*, but a checklist is not an edge until it is coded and tested ([[Probability and Statistics for Trading]]).

## Edgewise implementation (`src/edgewise/quant/gex.py`)
- Source: Yahoo option chains (free). Cboe's delayed-quote JSON (`cdn.cboe.com/api/global/delayed_quotes/...`)
  answers scripts with HTTP 403 (2026-11-25), so per the no-spoofing rule it is not used.
- Expiries out to 60 days; option roots filtered (SPX/SPXW, NDX/NDXP, QQQ) so adjusted contracts (QQQ 469.78) drop
  out; Black–Scholes gamma with r = q = 0 and each contract's Yahoo IV (absurd values → expiry median); 0DTE gets a
  1-day T (shortcut).
- Yahoo blanks NDX/QQQ/SPY open interest outside US hours (2026-11-25 06:12 UTC: zero), so a chain with fewer than
  500 contracts carrying OI is rejected and the last US-hours snapshot is served, marked "saved". A watcher re-reads
  every 30 min while the app runs.
- **Update 2026-11-25 (afternoon):** NDX and QQQ now read open interest from Nasdaq.com's option-chain JSON, which
  answers at all hours. Checked against the OCC series search (the clearing house), 669 of 812 NDX and 146 of 399 QQQ
  Dec-18 strikes were identical; the others differed by one day's change (OCC still listed the expired 24-Nov series).
  Nasdaq has no IV, so gamma uses the saved NDX implied-vol surface by moneyness and days (VXN if none). Yahoo is the
  fallback. First readings: NDX −$1.39 bn per 1%, flip ≈ 27,300 vs spot 26,214, call wall 25,850, put wall 27,000;
  QQQ −$3.5 bn, flip ≈ 663 vs 635, call wall 680, put wall 650.
- First reading (SPX, 2026-11-25 06:21 UTC, OI from 24 Nov): total **−$63.8 bn per 1%**, flip ≈ 7,430 with spot
  7,201 (below the flip), call wall and put wall both 7,000, largest OI strikes 8,000 / 7,000 / 6,000. One strike
  dominates: the Dec-18 7,000 put (OI 472,283, IV 0.29) alone is −$17.1 bn per 1%, checked by hand. Magnitudes
  depend on Yahoo's OI and the sign assumption; compare with a vendor before trusting the size.

## Objective detection rule
Regime = sign(total GEX); distance to flip = (spot − flip)/spot; walls = argmax call GEX, argmin put GEX.
**Not backtestable on free data:** historical daily open interest by strike is paid. To test it later, keep the daily
snapshots (`data/cache/quant/gex-*.json` holds only the newest today) and test once months have accumulated.

## Pitfalls
Sign assumption; stale OI; vendor-specific levels; IV errors move gamma; index vs ETF books differ (NDX and QQQ are
separate books on the same index, which is why the clip reads both).

## Used by
Quant → Volatility tab; [[VIX]]; [[Itô's Lemma]].

## Sources
SqueezeMetrics "Gamma Exposure" white paper (read 2026-11-25); Baltussen et al. JFE 2021; Ni, Pearson, Poteshman,
White RFS 2021; Barbon & Buraschi "Gamma Fragility"; Cboe 0DTE research; SpotGamma and Moomoo GEX explainers
(levels/conventions); Pan & Poteshman RFS 2006; Chen, Joslin & Ni (PNBO). Search date 2026-11-25.

## Connections (2026-11-27)
- **Trend or reversion by regime:** the claim is that positive dealer gamma damps moves (reversion) and negative gamma extends them (momentum). The matching tests are [[Variance Ratio and Hurst]] (VR below or above 1) and [[Time-Series Momentum]] (the intraday momentum paper in the table). Edgewise has no history of GEX, so VR by regime is untested.
- **A regime label:** sign(total GEX) is a two-state regime. See [[Regime Switching Models]]. It is observed from open interest, not estimated, and rests on the sign assumption in this note.
- **Vol clustering:** negative-gamma states should come with larger moves. Whether volatility clusters is checked with [[Autocorrelation and Ljung-Box]] on squared returns. Sizing from that is [[Volatility Targeting and Managed Portfolios]].
- **Data quality:** the open-interest sign problem is a data-level problem. See [[Market Data Levels (L1 L2 L3)]] on why side and aggressor matter.
- **Use:** context for US index trades (SPX, NDX, QQQ) and a possible veto on fading a move when gamma is negative. Status: not backtestable on free data (no OI history); the mechanism has peer-reviewed support, specific levels do not. No IDX or crypto use; Edgewise has no option data for IDX.
