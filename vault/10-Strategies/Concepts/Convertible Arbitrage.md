---
type: concept
status: draft
family: Quant
aliases: ['Convertible bond arbitrage', 'Convert arb', 'Buy-and-hedge convertible']
tags: [concept, quant, arbitrage, convertibles, volatility, credit]
source: claude
updated: 2026-12-05
---
# Convertible Arbitrage

## Definition
A **convertible bond** (CB) is a bond the holder can exchange for a fixed number of shares. It is a plain bond plus a
call option on the stock. **Convertible arbitrage** buys the CB and sells short some shares of the same stock, so the
position does not depend much on the stock's direction. What is left is paid for by:
- the bond's coupon (less dividends paid on the short shares, plus any interest earned on the short proceeds),
- the option: if the stock moves more than the CB's price assumed, re-hedging the delta makes money (long gamma),
- cheapness: the CB is priced below the model value.

Terms:
- Conversion ratio = face value / conversion price. Parity = conversion ratio x stock price.
- Premium = (CB price − parity) / parity.
- Bond floor = value of the coupons and face value as a plain bond, discounted at the issuer's credit spread.
- Delta Δ = change in CB price per unit change in parity. Hedge: short Δ x conversion ratio shares per bond.

The hedge removes stock direction. It does not remove interest-rate risk, credit-spread risk or volatility risk. A
trader may hedge those separately (rate swap, CDS), which brings in [[Capital Structure Arbitrage]].

## Objective detection rule
Cheapness test, using only inputs known at the close:
1. Price the CB with a model: bond floor plus option, on a lattice or Black-Scholes style formula, with the issuer's
   credit spread, the dividend, the call and put features and a volatility input.
2. Solve for the **implied volatility of the CB**: the volatility that makes the model equal the market price.
3. Compare it with a reference volatility for the stock (the market's implied volatility if options exist, otherwise a
   realised forecast, see [[Volatility Estimators]] and [[Range Forecast]]).
4. The CB is cheap when its implied volatility is below the reference by more than a threshold set before testing.
5. Set the hedge to the model delta and re-hedge when delta moves by a fixed band.

## Parameters
Volatility input, credit spread, stock borrow cost, re-hedge band, financing cost of the CB, minimum cheapness, and
issue size (small issues are hard to trade).

## Variants and where schools disagree
- **Delta-neutral, gamma trading:** keep delta near zero and harvest volatility.
- **Credit-hedged:** also hedge the credit spread, which turns the trade into a view on equity volatility against
  credit.
- **Busted convertibles:** the stock is far below conversion, so the CB trades as a bond. This is a credit trade.
- **Alpha or compensation.** Agarwal, Fung, Loon and Naik (2011) find that a simple buy-and-hedge strategy (long CB,
  short stock for the equity risk only) explains a substantial part of convertible-arbitrage hedge fund returns, and
  that supply of new CBs and market-wide extreme events matter for performance. That points to a liquidity and supply
  premium. Whether any skill remains after that is the open question.

## Pitfalls
- **Stale, indicative prices.** CBs trade over the counter. A model priced against a stale quote shows a cheapness
  that cannot be traded.
- **Forced unwinds.** Mitchell, Pedersen and Pulvino (2007, "Slow Moving Capital") study the 2005 convertible
  arbitrage episode, where fund redemptions pushed prices below fundamentals and the rebound took months. Funds hold
  a large share of the market, so their exits move prices. They also discuss the 1998 unwinds after LTCM.
- **Short-sale bans and borrow recalls** remove the hedge when it is needed.
- **Model risk.** The result depends on the volatility and credit-spread inputs, and on the call and put terms.
- **Leverage.** The spread is small, so funds lever it. A loss in the CB multiplies.
- **Lookahead:** do not use the final conversion or call outcome to pick trades.

## Data required
CB prices (dealer quotes, not free), the indenture terms (conversion price, call and put dates, dividend protection),
stock prices, stock borrow rates, issuer credit spread (CDS or bond yields) and option volatilities.

## In Lemma
**Shown:** Quant → Arbitrage (round 9): a worked example, bond floor plus calls by Black-Scholes, with the delta
hedge against the share price.

Context only. No free convertible-bond price source is known for IDX or for crypto, so nothing can be measured and
nothing is built. The option and volatility tools Lemma does have ([[Stochastic Models]], [[Itô's Lemma]] for delta
hedging) cover the equity half of the trade only. The nearest measured idea is [[Volatility Arbitrage]].

## Sources (checked 2026-12-05, abstracts and bibliographic records only)
- Agarwal, V., Fung, W. H., Loon, Y. C. and Naik, N. Y. (2011). Risk and return in convertible arbitrage: Evidence
  from the convertible bond market. *Journal of Empirical Finance* 18(2), 175-194.
  https://ideas.repec.org/a/eee/empfin/v18y2011i2p175-194.html
- Mitchell, M., Pedersen, L. H. and Pulvino, T. (2007). Slow Moving Capital. *American Economic Review* 97(2),
  215-220 (NBER Working Paper 12877). https://www.nber.org/papers/w12877 (the funds' share of the market and the LTCM
  point are from a search summary of the paper: unverified).
- Convertible bond valuation as a bond plus an option (Brennan and Schwartz, 1977) is the standard reference
  (unverified: not re-read).

## Links
[[Capital Structure Arbitrage]] · [[Volatility Arbitrage]] · [[Merger Arbitrage]] · [[Statistical Arbitrage]] ·
[[Stochastic Models]] · [[Itô's Lemma]] · [[Volatility Estimators]] · [[Quant]]
