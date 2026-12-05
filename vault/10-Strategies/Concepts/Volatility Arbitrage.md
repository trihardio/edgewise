---
type: concept
status: draft
family: Quant
aliases: ['Vol arb', 'Volatility risk premium', 'Variance swap', 'Delta-hedged option selling', 'Short volatility']
detector: edgewise.quant.vix:stats (vrp_series, vrp_mean, vix_above_rv)
tags: [concept, quant, arbitrage, options, volatility, variance-risk-premium]
source: claude
updated: 2026-12-05
---
# Volatility Arbitrage

## Definition
**Volatility arbitrage** trades the gap between the volatility that options price (**implied**) and the volatility
the asset delivers (**realised**). The position is hedged against direction, so it earns or loses on volatility
alone. Two common forms:

- **Delta-hedged option.** Buy or sell an option and hedge its delta with the underlying, re-hedging as the price
  moves. To first order, the profit of a delta-hedged long option over a small step is
  `0.5 x Gamma x S^2 x (realised variance − implied variance) x dt`. The long side wins when the asset moves more than
  options assumed. The short side wins when it moves less. See [[Itô's Lemma]] for the derivation.
- **Variance swap.** A contract that pays `N x (realised variance − K)` at expiry, with the strike K set from a strip
  of options. The Cboe VIX is built the same way: a model-free 30-day variance (see [[VIX]]).

The **variance risk premium** (VRP) is the average amount by which implied variance exceeds realised variance. On
average it is positive, so on average the seller of volatility is paid. Carr and Wu (2009) study five stock indexes
and 35 single stocks with variance swap rates built from options. They find the premium strongly negative for the
buyer of variance, not explained by common factors (size, book-to-market, momentum), and conclude that most of the
market premium comes from an independent variance risk factor. Bakshi and Kapadia (2003) reach the same sign from the
average gain of delta-hedged options.

## Objective detection rule
The premium measured after the fact, in volatility points (what Lemma's panel shows):

VRP(t) = implied(t) − realised(t to t + 21 sessions)

This needs the future month, so it is a **study** number, never a signal. A signal at t uses only what is known at t:

1. Implied side: the index (VIX for the S&P 500, VXN for the Nasdaq 100, DVOL for BTC and ETH) or an option's own
   implied volatility.
2. Forecast side: trailing realised volatility ([[Volatility Estimators]]), a HAR forecast ([[Range Forecast]]) or a
   fitted model ([[Stochastic Models]]).
3. Rich when implied exceeds the forecast by more than a threshold set before testing; cheap when it falls below.
4. Rich means sell volatility, cheap means buy it, with the option's delta hedged and costs counted.

## Parameters
Option tenor and strike, hedge frequency, the forecast model and its window, the threshold, position size against
the worst day, and exit rule (expiry or a stop on the volatility itself).

## Variants and where schools disagree
- **Straddle, strangle or variance swap.** The straddle has the exposure to the price in one strike. The variance
  swap has exposure to every strike.
- **Dispersion.** Sell index volatility and buy single-stock volatility, betting on correlation. Not measured here.
- **Term structure and skew trades** ([[VIX Term Structure]], [[Implied Volatility Skew]]) trade the shape of the
  surface, not its level.
- **Why the premium exists.** One school: volatility rises when markets fall, so a long-volatility position is an
  insurance and its holder pays for it, which is fair compensation for risk. Another: investors overpay for protection
  from habit or regulation, which is a mispricing that survives because selling it is dangerous. Bollerslev, Tauchen
  and Zhou (2009) add a different use: a high premium predicted higher returns of the stock market over the next
  months in their sample.
- **Fixed-income version.** Duarte, Longstaff and Yu (2007) study one of five fixed-income arbitrage strategies as
  volatility arbitrage, comparing the implied and realised volatility of interest-rate caps.

## Pitfalls
- **The tail.** Short volatility earns small, steady amounts and loses a lot in a few days. A positive average premium
  does not say the position is safe. The February 2018 collapse of an inverse-VIX exchange-traded note is the usual
  example (unverified here: not re-read).
- **Lookahead in the study number.** The VRP line in Lemma's panel stops 21 sessions before today because the realised
  side needs the month to finish.
- **Index against single stock.** The premium Lemma measures is the S&P 500's. Do not assume single stocks, other
  indexes or crypto behave the same way: markets move differently and each needs its own measurement.
- **Costs.** Option bid-ask spreads, margin and discrete hedging error can remove the gap. Nothing in the figures
  below includes them.
- **Wrong forecast.** The trade depends on forecasting realised volatility. In Lemma's test GARCH beat a naive
  forecast on one of five assets (see In Lemma).
- **A volatility index is not an instrument.** VIX is a number. Trading it needs futures or notes with their own roll
  costs ([[VIX Term Structure]]).

## Data required
Implied volatility (VIX family from Yahoo; Deribit DVOL; option chains), underlying prices, realised volatility from
daily or intraday bars, and for an actual trade the option quotes with bid and ask.

## In Lemma
- **Shown:** Quant → Volatility, panel "Variance risk premium" (`ui/src/quant/Volatility.tsx`, numbers from
  `src/edgewise/quant/vix.py`). Measured on 1990-01-02 to 2026-11-24 ([[VIX]]): the VIX was above the next 21 sessions'
  realised volatility on **85.2%** of days, by **4.0 points** on average (median 4.7). 82% of next-day moves fell
  inside VIX / sqrt(252) (a normal curve gives 68%).
- **Cannot be traded in Lemma.** There is no options order path: `src/edgewise/forwardtest` and
  `src/edgewise/portfolio` have no option instrument (searched 2026-12-05), and live execution is off. The premium is
  context for stops, size and range reads ([[Stochastic Models]]), never a trade signal.
- **Forecasting realised volatility is hard:** out of sample, GARCH(1,1) beat "the last 21 sessions repeat" on gold
  only; on the S&P 500, Nasdaq 100, Bitcoin and IHSG it did no better or was worse ([[Stochastic Models]], measured
  2026-11-26).
- **Crypto, round 8:** Deribit DVOL (free, daily from 2021-03-24) showed no evidence of a link to alt returns
  ([[2026-12-05 Strategies round 8, new sources and structure]], section 8). In [[Options Flow]] (hypothesis H5), DVOL
  told how big BTC's next move would be, not which way, and added little to plain realised volatility.
- **Skew:** high SKEW did not precede deeper S&P drawdowns ([[Implied Volatility Skew]]).
- **Not tested:** the VRP as a return predictor (Bollerslev, Tauchen and Zhou), dispersion, any option strategy with
  costs.

## Sources (checked 2026-12-05, abstracts and bibliographic records only)
- Carr, P. and Wu, L. (2009). Variance Risk Premiums. *Review of Financial Studies* 22(3), 1311-1341.
  https://econpapers.repec.org/RePEc:oup:rfinst:v:22:y:2009:i:3:p:1311-1341
- Bollerslev, T., Tauchen, G. and Zhou, H. (2009). Expected Stock Returns and Variance Risk Premia. *Review of
  Financial Studies* 22(11), 4463-4492. https://econpapers.repec.org/RePEc:oup:rfinst:v:22:y:2009:i:11:p:4463-4492
- Bakshi, G. and Kapadia, N. (2003). Delta-Hedged Gains and the Negative Market Volatility Risk Premium. *Review of
  Financial Studies* 16(2), 527-566. https://econpapers.repec.org/RePEc:oup:rfinst:v:16:y:2003:i:2:p:527-566
- Duarte, J., Longstaff, F. A. and Yu, F. (2007). Risk and Return in Fixed-Income Arbitrage: Nickels in Front of a
  Steamroller? *Review of Financial Studies* 20(3), 769-811. https://ideas.repec.org/a/oup/rfinst/v20y2007i3p769-811..html
  (full text read: the five strategies include volatility arbitrage).

## Links
[[VIX]] · [[Implied Volatility Skew]] · [[VIX Term Structure]] · [[Options Flow]] · [[Gamma Exposure (GEX)]] ·
[[Itô's Lemma]] · [[Stochastic Models]] · [[Volatility Estimators]] · [[Range Forecast]] ·
[[Convertible Arbitrage]] · [[Capital Structure Arbitrage]] · [[Statistical Arbitrage]] · [[Quant]]
