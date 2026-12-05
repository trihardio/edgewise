---
type: concept
status: draft
family: Quant
aliases: ['Gamma scalping', 'Delta-hedged straddle', 'Long gamma', 'Gamma trading', 'Scalping gamma']
detector: edgewise.quant.gamma (Quant → Models → Gamma scalping; API /api/lab/gamma)
tags: [concept, quant, options, volatility, variance-risk-premium, us]
source: claude
updated: 2026-12-05
---
# Gamma scalping

## Definition
Buy options (here an at-the-money straddle: one call and one put at the same strike), then trade the stock
against them so the position has no direction. When the stock moves, the options' delta changes by gamma per dollar;
the hedge sells into rises and buys into falls to bring the delta back. Each of those trades **locks in half of gamma
times the squared move**. The options lose time value every hour (theta), so the scalps only win if the stock moves
more than implied volatility (IV) said it would.

The whole idea fits in one line, from [[Itô's Lemma]] with r = q = 0:

  **P&L per step ≈ ½ Γ (ΔS)² + Θ Δt = ½ Γ S² × (realised variance − implied variance) × Δt**

because Black-Scholes gives Θ = −½ σ² S² Γ. So:
- The move counts **squared**: a 6% day pays 36 times a 1% day, not 6 times.
- The decay is fixed by the IV paid. The **breakeven daily move is IV / √252** (252 sessions a year): at 41.4% IV a
  stock must move about 2.6% a day, at 18% (SPY) about 1.1%.
- Gamma ∝ 1/√(time to expiry): a 1-day option has √45 ≈ 6.7 times the gamma of a 45-day one at the money, and
  the same multiple of decay. Short expiries are louder, not better.

It is the long side of [[Volatility Arbitrage]]: a bet that realised volatility beats implied. The
[[Gamma Exposure (GEX)]] page is the same arithmetic seen from the dealers' books.

## Objective detection rule
Lemma's model (`quant/gamma.py`), one session of real bars:
1. Strike K = the session's first price (a theoretical strike; listed strikes sit $1 to $5 apart). Long 10 straddles,
   100 shares each (1,000 shares a leg), so the dollars stay readable.
2. Ten lanes: 1, 2, 3, 5, 7, 10, 15, 20, 30 and 45 trading days to expiry at the open. Time runs in trading years
   (a session is 1/252), the 1d lane expires at the close. One IV for every lane.
3. Every bar: Δ, Γ, Θ at the time left. The hedge is short Δ as set at the last rebalance, and rebalances when
   **|Δ − Δ hedged| > band** (delta per straddle: tight 0.02, standard 0.05, wide 0.10). The open is the first hedge;
   the close is a mark, not a trade.
4. Per step: gamma P&L ½ΓΔS², decay ΘΔt, band P&L (Δ − Δ hedged)ΔS (the delta left open inside the band), and the
   **exact** P&L: the straddle repriced plus the hedge's P&L. Exact − (gamma + decay + band) is the Taylor
   expansion's error, shown so the approximation is never taken on trust.
5. Banked at a rebalance = ½ Γ at the previous rebalance × (move since then)².
6. Hedge costs = shares traded × (config/markets.yaml `us.slippage_bps` of price + `us.fees.per_share`), shown with
   and without. The option's own bid/ask is not charged; it is usually the larger cost.

## Parameters
| Name | Default | Notes |
|---|---|---|
| r, q | 0, 0 | one session; as in quant/gex.py |
| Day count | 252 | IV annualised over sessions; breakeven = IV/√252 |
| Size | 10 straddles | 1,000 shares a leg |
| Band | standard 0.05 | tight 0.02, wide 0.10 (delta per straddle) |
| IV | sourced | VIX (SPY) or VXN (QQQ) close of the session before; else the option chain's ~30-day ATM IV now (labelled "today's, not that session's"); a slider overrides |
| Bars | Yahoo 1m | the last 30 days; LSE 15s when keyed and lse.bars serves 15s |

## Variants and where schools disagree
- **Hedge timing.** Fixed time steps, a delta band (used here), or a price band. Tighter bands track the
  continuous-hedge P&L closer but trade more; wider bands leave delta open, which adds noise with zero mean but no
  edge. Measured on NVDA 2026-12-04, 30d lane: tight 17 rebalances, standard 3, wide 0; the gamma P&L is the same
  ($223), the delta left open makes the exact P&L −$174, −$228 and −$381.
- **Which vol to hedge at.** Hedging with implied vol (here) makes P&L path dependent; hedging with realised vol
  locks the total but is unknowable in advance (Ahmad and Wilmott, "Which free lunch would you like today, Sir?",
  Wilmott Magazine 2005; not re-read for this note).
- **Time clock.** Lane in trading days with the session carrying the whole day's decay (here) vs calendar time
  with weekend decay; a clock where the night carries some variance would charge the session less.

## Pitfalls
- **The variance risk premium.** Implied vol has sat above realised most of the time (see In Lemma): long gamma pays
  for insurance. The toy can show a winning day; the history shows how rare they are.
- **The overnight gap is not scalped.** A session-only scalper pays a full day of decay and sees only the intraday
  moves. NVDA 2026-12-04 gapped 7% down at the open (close to close 8.1%); the hedge saw 2.9%.
- **VIX is not at-the-money IV.** VIX is the 30-day variance-swap rate; it sits above ATM IV by the skew. On
  2026-12-04 Yahoo's SPY 31-Dec ATM IV read 17.1% to 17.7% against VIX 21.67. A straddle priced at VIX is dearer
  than the real one, so losses measured at VIX are an upper bound (three scales are shown).
- **Data.** Yahoo's first 1m bar of a session changed between reads on 2026-12-05 (NVDA 09:30 bar: open 140.05 with
  the opening auction in one read, 139.6488 in four later ones). The strike follows the bars as read.
- **Near expiry the expansion fails.** The 1d lane's approximation error was $19 on a $1,506 loss (NVDA 2026-12-04);
  every other lane under $1.
- **No lookahead:** the IV is known at the open (the index close of the day before) or labelled as today's.

## Data required
Intraday bars (Yahoo 1m: last 30 days, at most 8 days a request, measured 2026-12-05), daily bars for the close to
close move, an IV (VIX/VXN closes from Yahoo, or an option chain).

## In Lemma
Quant → Models → **Gamma scalping**: a 3D gamma field (lanes × time × log gamma P&L per step, rebalances drawn
large, the spot path behind), gamma P&L against decay, spot, banked per rebalance on a log scale, and breakeven
against three delivered moves (close to close, Parkinson, the scalped steps). Measured 2026-12-05
([[2026-12-05 Gamma scalping, measured]]):
- **SPY 1993-2026, VIX as IV, 21-day straddle hedged daily to expiry:** won 16.7% of 8,500 overlapping starts, mean
  −19.4% of the premium (median −23.0%); in-sample 1993-2015 16.5%, out-of-sample 2016-2026 16.8%.
- **One session at a time (same data):** won 19.4% of 8,520 days, mean −0.88% of premium.
- **Priced at 0.8 × VIX** (about where SPY ATM IV sat on 2026-12-04): to expiry won 41.8%, mean +0.96%
  (in-sample +1.34%, out-of-sample 0.00%). The answer hangs on the IV paid.
- **Intraday, 20 SPY sessions of Yahoo 1m (2026-11-06 to 12-04), hedged every minute at the prior VIX close:**
  realised beat VIX on 2 of 20; the 30d lane won 2 of 20 (mean −0.82% of premium).

## Used by
- Quant → Models → Gamma scalping (`ui/src/quant/lab/GammaScalp.tsx`)
- [[Volatility Arbitrage]], [[VIX]], [[Implied Volatility Skew]], [[Volatility Estimators]] (Parkinson)
