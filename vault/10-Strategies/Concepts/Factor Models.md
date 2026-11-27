---
type: concept
status: draft
family: Quant
aliases: ['Fama-French', 'Three-factor model', 'Five-factor model', 'Carhart four-factor', 'Multi-factor model', 'APT']
detector: not implemented (needs factor return series); single-factor case is edgewise.quant.capm
tags: [concept, quant, asset-pricing, factors]
source: claude
updated: 2026-11-25
---
# Factor Models

## Definition
A **factor model** says an asset's return is explained by its exposure to a few common sources of return, called factors,
plus a part that is its own. The CAPM ([[CAPM and Beta]]) is the one-factor case: the factor is the market. Later models add
**long-short portfolios built from stock traits** that were found to earn returns the market factor misses.

`R_asset - rf = alpha + b1 x F1 + b2 x F2 + ... + residual`

Each `b` is a **loading** (a beta to that factor). Alpha is what is left unexplained. Common sets:

| Model | Factors | What each factor is |
|---|---|---|
| CAPM (Sharpe 1964, Lintner 1965) | MKT | Market return minus rf |
| Fama-French three (1993) | MKT, SMB, HML | SMB: small minus big stocks by market value. HML: high minus low book-to-market (value minus growth) |
| Carhart four (1997) | the three plus MOM | MOM (also UMD): past 12-month winners minus losers, skipping the last month ([[Cross-Sectional Momentum]]) |
| Fama-French five (2015) | MKT, SMB, HML, RMW, CMA | RMW: robust minus weak operating profitability. CMA: conservative minus aggressive investment (asset growth) |

For a trader: a factor model splits "why did this stock go up" into market, style (small, cheap, profitable, trending) and
stock-specific. A stock that beat the index may only have been small, cheap and trending: that earns no alpha. It also shows
hidden overlap in a book: five different stocks can be one bet on the same factor.

## Objective detection rule
Time-series regression, causal if every window ends at t:
1. Choose factor return series `F_k` on the asset's dates (daily or monthly).
2. Over the trailing window run OLS of `R_asset - rf` on the factors. Intercept = alpha, slopes = loadings, R-squared =
   share explained.
3. The factors themselves are built by sorting stocks on a trait known at the start of each period, then going long the top
   group and short the bottom (value-weighted in Fama-French). Build with the trait as of the **previous** period end.

**Not implemented in Edgewise.** `edgewise/quant/capm.py` covers the one-factor case. A multi-factor version needs factor
return series. The free price-only factors (market, momentum, low-beta, residual volatility) can be built from daily bars;
size needs historical market value, and value, profitability and investment need point-in-time fundamentals. None of those is
available free for the IDX or crypto lists here (see Pitfalls).

## Parameters
| Name | Default | Notes |
|---|---|---|
| window | 36 to 60 months (monthly) or 252 days | Longer smooths loadings but hides change. |
| sort breakpoints | median size, 30/70% of value | Fama-French's choice; other schools use deciles or terciles. |
| weighting | value-weighted | Equal weight lets micro caps dominate. |

## Variants and where schools disagree
- **Risk or mispricing?** Fama and French treat size and value premiums as compensation for risk. Behavioural economists
  read them (and momentum) as investor error. The regression is the same; what you may rely on in the future differs.
- **Which factors survive?** In the five-factor paper HML became redundant, but the authors caution the result may be
  specific to their sample. The q-factor model of Hou, Xue and Zhang is a rival with investment and profitability factors.
- **Momentum is outside the Fama-French set** in their own models; Carhart added it for fund evaluation.
- **Crypto:** a three-factor model (market, size, momentum) is the published candidate; the stock factors do not carry over.

## Pitfalls
- **Factor zoo:** hundreds of published factors; many do not hold out of sample. Count how many were tried.
- **Look-ahead in sorts:** using this year's book value for last year's portfolio. Lag fundamentals by their release delay.
- **Survivorship and micro caps:** premiums are biggest in the smallest, least tradable stocks.
- **IDX:** lot size 100, auto-rejection limits and thin trading mean a size or value premium on paper may not be tradable.
- **Alpha depends on the model:** a stock has alpha against CAPM and none against a four-factor model. Say which.

## Data required
Daily or monthly asset returns plus factor returns. US factor series are published free by Kenneth French's data library
`(unverified: not opened in this session)`; no free IDX or crypto factor series is known to this repo.

## Used by
- [[CAPM and Beta]], [[Low-Beta Anomaly]], [[Cross-Sectional Momentum]], [[Linear Algebra for Trading]] (regression, PCA of returns).
- Nothing in the screener or strategies uses a factor model yet.

## Evidence
- **Fama and French (1993)**, "Common risk factors in the returns on stocks and bonds", *Journal of Financial Economics* 33(1), 3-56:
  five factors in all (three stock factors: market, size, book-to-market; two bond factors: maturity and default risk);
  they seem to explain average returns on stocks and bonds. Abstract checked.
- **Carhart (1997)**, "On Persistence in Mutual Fund Performance", *Journal of Finance* 52(1), 57-82: common stock-return
  factors and fund expenses almost completely explain the persistence of equity fund returns, so the data do not support
  skilled managers. The four-factor model adds momentum to the three factors. Abstract checked. Choi and Zhao (a later paper
  named in a search result) report that persistence found in 1963-1993 is not there in 1994-2018 (not read).
- **Fama and French (2015)**, "A five-factor asset pricing model", *Journal of Financial Economics* 116(1), 1-22: with profitability
  and investment added, the value factor becomes redundant for average returns in their sample; they warn the result may be
  sample-specific. Checked from search-result excerpts; the volume and pages come from a citing paper's reference list.
- **Fama and French (2012)**, "Size, value, and momentum in international stock returns", *Journal of Financial Economics* 105(3),
  457-472: 23 developed markets in four regions (North America, Europe, Japan, Asia Pacific); value premiums in all four regions that,
  except in Japan, shrink as size grows; momentum everywhere except Japan. The abstract says nothing about Indonesia, which is
  not among their developed markets.
- **Liu, Tsyvinski and Wu (2022)**, "Common Risk Factors in Cryptocurrency", *Journal of Finance* 77(2), 1133-1177: a three-factor
  model (crypto market, size, momentum) explains the cross-section of coin returns; weekly momentum was significant among
  above-median-size coins and not below the median. Checked from the NBER and EconPapers listings.

## Measured on Edgewise data (2026-11-25)
**No factor regression was run.** The data to build size, value, profitability and investment factors for IDX or the
Nasdaq-100 list point-in-time is not free, and a factor built from today's market values would be look-ahead. What `scripts/learn_capm.py`
does measure are the price-only pieces, each in its own note:
- market beta as a predictor: [[CAPM and Beta]] (no reliable slope, IDX or Nasdaq-100);
- 12-1 momentum quintiles: [[Cross-Sectional Momentum]] (inconclusive);
- residual volatility and beta sorts: [[Low-Beta Anomaly]] (no low-risk advantage, and the sign for high residual volatility is
  the opposite of the published one, once at 95%).
Result: nothing here gives a reason to wire a factor model into the screener. A factor model is still the right tool to ask
"is this return just exposure?", and it is cheap to add once a free factor series is chosen.

## Connections (2026-11-27)
- **Residual and spread:** a factor model's residual is the part that is the stock's own. A pair spread is a two-asset residual. See [[Cointegration and Pairs]]; it failed on IDX in [[2026-11-27 Time-series tests on IDX]].
- **Count the bets:** loadings on a few factors say how many independent bets a book holds. The idea is in [[Fundamental Law of Active Management]]. [[Linear Algebra for Trading]] measured about 1.4 effective bets in 8 large crypto coins.
- **Factor zoo:** more factors tried means a higher bar. See [[Deflated Sharpe Ratio and Backtest Overfitting]].
- **Price-only factors Edgewise can build:** low beta ([[Low-Beta Anomaly]]), residual volatility ([[Idiosyncratic Volatility Puzzle]]), lottery payoff ([[MAX Effect (Lottery Stocks)]]), illiquidity ([[Amihud Illiquidity]]), short-term reversal ([[Short-Term Reversal]]), momentum. IDX versions are tested in [[2026-11-27 Quant anomalies on IDX]] (check it).
- **Moving loadings:** [[Kalman Filter for Trading]] and [[Regime Switching Models]] are the two usual ways to let loadings change (hypothesis).
- **Use:** a factor split can veto "alpha" that is only exposure (US, since size and value series exist there). Not wired in; no free IDX or crypto factor series. Do not port stock factors to crypto.
