---
type: concept
status: draft
family: Quant
aliases: ['12-1 momentum', 'Relative-strength momentum', 'Winners minus losers', 'WML', 'UMD', 'Jegadeesh-Titman momentum']
detector: ranking in scripts/learn_capm.py (mom = close[t-21] / close[t-252] - 1); no DSL function yet
tags: [concept, quant, asset-pricing, momentum]
source: claude
updated: 2026-11-25
---
# Cross-Sectional Momentum

## Definition
Stocks that did best over the past year tend to keep doing better than stocks that did worst, over the next few months.
This is **cross-sectional** (relative) momentum: it ranks stocks against each other on the same date and buys the top group.
It differs from **time-series** momentum (an asset's own past return predicting its own future, no ranking) and from trend
following on a chart ([[Dow Theory]], moving averages).

The standard signal is **12-1**: the return from 12 months ago to 1 month ago. The most recent month is **skipped** because
returns over one month tend to reverse, not continue.

## Objective detection rule
At each month end t, using only closes up to t:
1. `mom = close[t - 21 bars] / close[t - 252 bars] - 1` (21 and 252 trading days).
2. Rank every stock with a valid `mom` on that date. Quintile 5 = highest.
3. Buy quintile 5 at the **next bar's open**, hold one month, rebalance. The classic long-short sells quintile 1.
4. Skip a stock with no trade (zero volume) on the signal bar; fill the ranking only from stocks that traded.

## Parameters
| Name | Default | Notes |
|---|---|---|
| formation | 12 months | Jegadeesh and Titman tested 3 to 12 months. |
| skip | 1 month (21 bars) | Avoids short-term reversal. |
| holding | 1 month | Their holding periods ran 3 to 12 months; shorter is common in practice. |
| groups | quintiles (deciles in the papers) | With 45 names a decile is 4 or 5 stocks. |

## Variants and where schools disagree
- **Cause:** risk (Fama-French treat it as a factor, Carhart added it to their model), behavioural (investors under-react,
  then chase), or both. The practical difference: if it is a behavioural pattern, it can be traded away.
- **Time-series vs cross-sectional**, 52-week-high momentum, industry momentum, residual (beta-stripped) momentum: all variants.
- **Where it works:** strongest in the US. Outside it: momentum in every developed region of Fama and French (2012) except Japan,
  weaker in East Asia in Chui, Titman and Wei (2010).

## Pitfalls
- **Momentum crashes.** After market declines in high-volatility "panic" states, the loser leg rebounds and the long-short
  loses heavily, in the same months as market rebounds (Daniel and Moskowitz). Size the long-short for that tail.
- **Short horizon is not momentum.** One-month returns reverse. A screen that ranks on 20-bar relative strength is in
  reversal territory ([[Mean Reversion Extremes]]), not in 12-1 momentum.
- **Turnover and costs:** the long-short is traded often; on IDX the round trip is 0.15% buy + 0.25% sell + slippage, and the long
  leg only is possible for most retail accounts.
- **Survivorship:** past winners in today's index list are over-represented (they got in because they won).
- **Overlapping holding periods** make monthly results autocorrelated; use block bootstraps.
- **Crypto:** momentum is shorter-lived (weekly) and concentrated in larger coins.

## Data required
Daily closes. Free.

## Used by
- Not used by a strategy. The screener's `relative_strength` confirmation (`src/edgewise/screener/hunt.py`) is a **20-bar** return
  versus the benchmark (BTC for crypto, the liquid-IDX median for IDX): a 1-month relative return, which is not 12-1.
- [[Factor Models]], [[Low-Beta Anomaly]], [[CAPM and Beta]] (alpha persistence is a related, weaker claim).

## Evidence
- **Jegadeesh and Titman (1993)**, "Returns to Buying Winners and Selling Losers: Implications for Stock Market Efficiency",
  *Journal of Finance* 48(1), 65-91: strategies that buy past winners and sell past losers generated significant positive
  returns over 3 to 12 month holding periods; the profits were not due to systematic risk or delayed reaction to common
  factors (per the abstract on EconPapers; the UCLA Anderson summary cites the sample 1965-1989).
- **Jegadeesh (1990)**, "Evidence of Predictable Behavior of Security Returns", *Journal of Finance* 45(3), 881-898: negative first-order
  serial correlation in monthly stock returns, highly significant (abstract checked). This is why 12-1 skips the last month.
- **Carhart (1997)**, *Journal of Finance* 52(1), 57-82: momentum added as a fourth factor ([[Factor Models]]).
- **Daniel and Moskowitz (2016)**, "Momentum crashes", *Journal of Financial Economics* 122(2), 221-247: crashes are partly forecastable and
  occur in "panic" states, after market declines with high volatility, contemporaneous with market rebounds; a dynamic version
  roughly doubles the Sharpe ratio of the static one. Checked on the NBER and working-paper abstracts.
- **Fama and French (2012)**, *Journal of Financial Economics* 105(3), 457-472: momentum in every region except Japan, abstract checked.
- **Chui, Titman and Wei (2010)**, "Individualism and Momentum around the World", *Journal of Finance* 65(1), 361-392: momentum profits
  are higher in countries that score higher on individualism, and much weaker in East Asia. Checked on summaries; Indonesia is
  not named in what I read.
- **Liu, Tsyvinski and Wu (2022)**, *Journal of Finance* 77(2), 1133-1177: crypto momentum is a priced factor; weekly momentum significant
  in the above-median-size group only. See [[Factor Models]].
- No Indonesian-specific momentum study was found in this session.

## Measured on Edgewise data (2026-11-25)
Setup, universes, bar sanity and survivorship warning: see [[CAPM and Beta]]. Script `scripts/learn_capm.py`, JSON
`vault/10-Strategies/assets/concepts/learn-capm.json`. Monthly decisions, entry next open, 1-month forward return, IS to 2023-03-31 (97 or 99 months)
and OOS 42 months, 95% bootstrap intervals over months. Costs are not applied (rank test).

**H4: 12-1 momentum quintiles.** Top minus bottom quintile, %/month:

| Universe | IS (95% CI) | OOS (95% CI) | Verdict |
|---|---|---|---|
| IDX LQ45 | +0.66 (-1.24, +2.50) | +0.13 (-2.96, +3.28) | inconclusive |
| Nasdaq-100 | -0.14 (-1.18, +0.80) | +2.79 (-0.78, +6.26) | inconclusive |

Top-quintile mean next-month return (universe average in brackets): IDX IS 2.58% (1.45%), OOS 1.01% (0.79%); Nasdaq-100 IS 1.99%
(1.85%), OOS 5.28% (2.61%). Share of positive stock-months in the top quintile vs the universe: IDX IS 52.9% vs 51.0% (difference
-2.3 to +6.1 points), OOS 43.4% vs 46.8% (-8.6 to +2.1); Nasdaq-100 IS 55.4% vs 57.8% (-5.0 to +0.2), OOS 57.6% vs 56.5% (-4.9 to +6.7).
Every interval covers the baseline. IDX: positive spread in both periods, but the OOS one is a quarter of the IS one and
indistinguishable from zero. Nasdaq-100: no momentum in 2015-2023, a positive but unconfirmed spread in 2023-2026. Over the
whole sample this is a weak, unproven tilt, in a list that is biased toward winners. **Verdict: inconclusive, not a tested edge.**

**What it means for the screener.** Nothing here supports `relative_strength` (20-bar) as an edge, and it measures a different
horizon than 12-1. If it stays, keep it as a trend-quality flag with no weight beyond what the Screener's own graded
learning gives it (`screener/learn.py`), not as a published factor.

## Connections (2026-11-27)
- **Time series vs cross section:** the own-past-return version is [[Time-Series Momentum]]. Its condition is persistence, which [[Variance Ratio and Hurst]] tests. In [[2026-11-27 Time-series tests on IDX]], variance ratios say random walk for most liquid IDX stocks and the IHSG. Where they reject, trending beats mean-reverting about 3 to 1. Illiquid names look mean-reverting from stale prices.
- **The skipped month:** the 12-1 skip exists because one-month returns reverse. See [[Short-Term Reversal]]. Same-month autocorrelation is tested with [[Autocorrelation and Ljung-Box]]: on volatility-scaled IDX returns the median lag-1 autocorrelation is +0.009 ([[2026-11-27 Time-series tests on IDX]]).
- **Relatives:** [[52-Week High Anchoring]] and [[High-Volume Return Premium]] are momentum-like ranks built from price and volume. Edgewise's 52-Week High strategies are the nearest tested form on IDX.
- **Crashes:** the dynamic version in Daniel and Moskowitz scales exposure by recent volatility. See [[Volatility Targeting and Managed Portfolios]] (hypothesis for Edgewise).
- **Trials:** momentum is one of many tested factors. See [[Deflated Sharpe Ratio and Backtest Overfitting]].
- **Use:** a top-quintile rank could back a long, never veto one. Market: US first (strongest there). IDX: measured here as inconclusive (LQ45), and re-measured in [[2026-11-27 Quant anomalies on IDX]] (check it). Crypto: weekly horizon, larger coins only. Do not port.
