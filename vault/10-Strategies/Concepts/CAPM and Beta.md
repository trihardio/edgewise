---
type: concept
status: draft
family: Quant
aliases: ['CAPM', 'Capital Asset Pricing Model', 'Beta', 'Security Market Line', "Jensen's alpha", 'Systematic risk', 'Idiosyncratic risk']
detector: edgewise.quant.capm (rolling_capm, expected_return, profile)
tags: [concept, quant, asset-pricing]
source: claude
updated: 2026-11-25
---
# CAPM and Beta

## Definition
The **Capital Asset Pricing Model** says one thing drives the extra return an asset earns over cash: how much it moves
with the market. That sensitivity is **beta**. The model says the expected return is a straight line in beta, the
**security market line** (SML):

`E[R] = rf + beta x (E[Rm] - rf)`

- **Beta** = cov(asset, market) / var(market). Beta 1.5 means the asset has moved about 1.5% when the market moved 1%.
- **Systematic risk** is the part of the asset's variance the market explains: beta squared x market variance. The CAPM
  pays for this part only.
- **Idiosyncratic (residual) risk** is the rest. It can be diversified away, so the CAPM says it earns nothing.
- **R-squared** is the share of variance that is systematic.
- **Jensen's alpha** is the intercept of the regression of the asset's excess return on the market's excess return.
  It is the return left after paying for beta. Positive alpha means the asset beat the SML line.

For a trader who picks stocks and sizes positions, beta answers two practical questions. How much market risk is this
position carrying, whatever its story? And did this stock's past return come from the market or from the stock itself?

## Objective detection rule
All causal: the value at bar t uses returns up to and including t (`edgewise/quant/capm.py`, tested in `tests/test_capm.py`).
1. Take daily closes of the asset and the benchmark. Keep the dates **both** traded. Simple returns on those dates only:
   a day the asset did not trade becomes one longer return for both series, never a zero.
2. Excess returns: subtract `rf / periods` from each.
3. Over the trailing `window` returns: `beta = cov(a, m) / var(m)`.
4. `alpha = (mean(a) - beta x mean(m)) x periods` (annualised, a fraction).
5. `r2 = cov(a, m)^2 / (var(a) x var(m))`; `resid_vol = sqrt((var(a) - beta^2 x var(m)) x periods)`.
6. `profile(symbol, benchmark)` returns the latest values plus the standard error of beta,
   `sqrt((1 - r2) / (n - 2)) x sd(a) / sd(m)`.
7. `expected_return(beta, rf, premium) = rf + beta x premium`: a point on the SML.

## Parameters
| Name | Default | Notes |
|---|---|---|
| window | 252 days | One trading year. Shorter is noisier; longer drifts with the business. |
| rf | 0 | Annual rate. At 0 the alpha of a beta-1.5 stock is off by 0.5 x rf: small at low rates, not at 6%. |
| periods | 252 (365 for crypto) | Annualisation. |
| benchmark | IDX: `^JKSE`; US: QQQ or SPY; crypto: BTC | The benchmark is a choice, not a fact (see Variants). |

## Variants and where schools disagree
- **Sharpe-Lintner** CAPM has a risk-free asset and a line through rf. **Black's zero-beta** version drops the
  risk-free asset: the line can be flatter and start above rf. The data fit the flatter line better (see Evidence).
- **Which market?** The true market portfolio (all assets) cannot be observed, so every test is also a test of the
  benchmark. A benchmark of the same country's stocks is standard; for IDX that is the Jakarta Composite, a price index
  with no dividends, while adjusted stock prices include them. This adds a small upward drift to measured alphas.
- **Beta estimation:** plain OLS, or beta shrunk toward 1 because noisy extreme betas tend to move toward the middle
  (the Vasicek / Blume idea, unverified here; the measured betas below show the spread is wide: 10th to 90th percentile
  0.48 to 1.62 on IDX and 0.31 to 1.53 on the Nasdaq-100 list).
- **Thin trading:** a stock that trades rarely reacts to the market with a lag, so same-day beta reads too low.
  Fixes add lagged market terms (Scholes-Williams, Dimson; unverified here).
- **Does beta even matter?** Fama and French (1992) say not much. Frazzini and Pedersen (2014) say it matters in the
  wrong direction. See [[Low-Beta Anomaly]] and [[Factor Models]].

## Pitfalls
- **Beta is noisy.** With 252 daily returns the standard error of beta is often 0.1 to 0.2. A 1.3 and a 1.0 are not
  reliably different. Show `beta_se` next to every beta.
- **Alpha is far noisier than beta.** Its annual standard error is about `resid_vol / sqrt(years)`. A stock with 30%
  residual volatility measured over 1 year has an alpha standard error near 30 points: a measured +10% is a third of one
  standard error. Treat a trailing alpha as a description of the past, not a skill estimate.
- **Look-ahead:** never compute beta on the full sample and then use it to select the same sample. Use the trailing window only.
- **Stale prices:** zero-volume bars on IDX hold the last price. Treat them as missing, not as a zero return.
- **Benchmark mismatch:** a US stock against the Jakarta index, or a crypto coin against the S&P, measures nothing useful.
- **Regime:** beta is not constant. It moves with the stock's leverage, the cycle and the sample window.

## Data required
Daily closes for the asset and a benchmark; free (Yahoo, Binance).

## Used by
- `edgewise.quant.capm.profile` for a per-symbol beta, alpha, R-squared and residual-volatility read.
- Position sizing and portfolio-beta checks (not wired into `risk.check`; no limit in `config/risk.yaml` is based on beta).
- [[Linear Algebra for Trading]] (beta as a regression slope), [[Factor Models]], [[Low-Beta Anomaly]], [[Cross-Sectional Momentum]].

## Evidence
Each claim is checked against a source page unless marked `(unverified)`.
- **Sharpe (1964)**, "Capital Asset Prices: A Theory of Market Equilibrium under Conditions of Risk", *Journal of
  Finance* 19(3), 425-442: the model. Citation checked on the web. **Lintner (1965)** derived the same model independently,
  *Review of Economics and Statistics* 47(1) `(unverified: no page returned the title and pages)`.
- **Jensen (1968)**, "The Performance of Mutual Funds in the Period 1945-1964", *Journal of Finance* 23(2), 389-416: introduced
  the alpha as a performance measure; on 115 funds the average fund did not beat its costs.
- **Black, Jensen and Scholes (1972)**, "The Capital Asset Pricing Model: Some Empirical Tests", in *Studies in the Theory of
  Capital Markets* (Praeger), pp. 79-121, NYSE stocks 1926-1965: reported that the model does not describe returns well.
  The direction usually quoted (the line is flatter than the CAPM says: low-beta stocks earn more, high-beta less) is
  `(unverified: I could not retrieve the text; a search summary of this paper gave the opposite wording, so do not rely on it)`.
- **Fama and French (1992)**, "The Cross-Section of Expected Stock Returns", *Journal of Finance* 47(2), 427-465, US stocks
  1963-1990: the relation between market beta and average return is flat, even when beta is the only explanatory variable;
  size and book-to-market explain the cross-section. Abstract checked. Chan and Lakonishok (1992) disputed how far this
  kills beta (named in a search result, paper not read).
- **Fama and MacBeth (1973)**, *Journal of Political Economy* 81(3), 607-636: the cross-sectional regression method used in
  the measurement below. A secondary summary says they found a positive beta-return relation in their sample
  `(unverified)`; a 2007 replication cited in the FORRT atlas could not confirm a positive trade-off.
- **Fama and French (2004)**, "The Capital Asset Pricing Model: Theory and Evidence", *Journal of Economic Perspectives* 18(3),
  25-46: conclude the empirical failures invalidate most uses of the model (abstract-level claim; full text not retrieved).

## Measured on Edgewise data (2026-11-25)
Script: `scripts/learn_capm.py`; numbers: `vault/10-Strategies/assets/concepts/learn-capm.json`. Free data only (Yahoo
daily adjusted, Binance). Each month-end: features from closes up to that close, entry at the next open, forward return
open to open one month later. First 70% of decision dates in-sample (IS), last 30% out-of-sample (OOS), 95% bootstrap
intervals over decision dates. **Survivorship:** both stock lists are today's, so every average return is biased upward.

**Universes.** IDX: the 45 names of `config/universe/lq45.csv` (list dated 2026-09-17) against `^JKSE`. Nasdaq-100: 100
names of `config/universe/ndx100.csv` (GOOG dropped as a duplicate company) against QQQ. Decisions 2015-01-30 to 2026-09-30:
IDX 97 IS + 42 OOS months, 3320 + 1789 stock-months (about 34 and 43 names a month, so about 7 to 9 per quintile);
Nasdaq-100 99 + 42 months, 8200 + 3950 stock-months. IS ends 2023-03-31.

**Bar sanity (before trusting the data).** LQ45 daily bars with zero volume: 4% in 2014, 8-11% in 2016-2018, 6% in 2019, 1%
in 2020, under 0.4% from 2021. Flat bars (open = high = low = close) 6-14% in 2014-2019. Zero or negative prices: none.
Nasdaq-100 list: about 1% zero-volume bars until 2023, none in 2025-2026. Crypto: none. Rule applied: a stock bar with
zero volume is treated as no trade. One data error was found and removed (IDX only): `MAPI.JK` flips between -90% and +900%
in May 2018 (an unadjusted split); 15 stock-months dropped. The five jumps over 50% in the Nasdaq-100 list are real
earnings moves and stay in. This rule was added after a first run showed an +929% month; the first run's IDX numbers
differed by a few tenths of a percent.

**H1: does trailing 252-day beta predict next-month return (the slope of the SML)?** Top quintile minus bottom, per month:

| Universe | IS spread (95% CI) | OOS spread (95% CI) | Verdict |
|---|---|---|---|
| IDX LQ45 | -0.27% (-1.92, +1.27) | +0.28% (-2.79, +3.23) | inconclusive |
| Nasdaq-100 | +0.50% (-0.81, +1.77) | +4.59% (+0.20, +8.99) | OOS only, one regime |

The Nasdaq-100 OOS result covers April 2023 to September 2026, an AI-led rally where high-beta tech won; IS shows no
such slope. Treat it as one regime, not a confirmed SML. Fama-MacBeth slope (return per 1.0 of beta, %/month) against the
market's own mean return, which is what the CAPM says the slope should be:
IDX IS -0.62 vs market +0.29; OOS +0.57 vs -0.56. Nasdaq-100 IS +0.52 vs +1.41 (the line is flatter than the market
return, gap -0.89, CI -2.05 to +0.22); OOS +2.94 vs +2.02. Every gap's interval covers zero, so the data cannot separate
"flatter than CAPM" from "equal to CAPM". With 42 OOS months a spread below about 3% a month cannot be detected.

**H2: do low-beta quintiles have better risk-adjusted returns?** Sharpe of the lowest minus the highest beta quintile
(annualised, rf 0): IDX IS +0.37 (-0.27, +1.01), OOS -0.08 (-0.98, +0.78); Nasdaq-100 IS +0.43 (-0.15, +1.04), OOS -0.63
(-2.55, +1.27). Alpha of the low minus the high quintile on the benchmark (%/month): IDX +0.59 (-0.75, +2.02) IS, -1.01 (-3.02,
+0.92) OOS; Nasdaq-100 +0.57 (-0.38, +1.52) IS, +0.27 (-2.53, +3.46) OOS. Hit rate of positive stock-months, lowest quintile
against the universe: IDX IS 46.2% vs 51.0% (difference -8.5 to -1.1 points: the low-beta quintile had fewer winning months
although its mean was higher); IDX OOS 43.6% vs 46.8% (covers 0); Nasdaq-100 IS 58.2% vs 57.8% and OOS 55.2% vs 56.5% (both cover 0).
No low-beta Sharpe advantage in either universe or period. Verdict: **no edge, inconclusive** (the sign flips between IS and OOS).

**H3: does a positive trailing 12-month Jensen's alpha persist?** Names with alpha above 0 (about 60% of names) minus the rest,
next 1 and 3 months, mean difference in %: IDX 1m IS +0.15 (-0.90, +1.16), OOS +0.52 (-0.99, +2.15); 3m IS +0.45 (-3.36, +3.65), OOS
+1.95 (-1.57, +5.80). Nasdaq-100 1m IS -0.28 (-0.89, +0.29), OOS +1.00 (-0.36, +2.35); 3m IS -1.13 (-2.59, +0.40), OOS +2.25
(-0.72, +5.59). The 3-month windows overlap, so the intervals use 3-month blocks. Hit rates of the positive-alpha group
(IDX 1m: 51.7% IS vs 51.0% baseline, 46.2% OOS vs 46.8%; Nasdaq-100 1m: 57.9% vs 57.8%, 56.8% vs 56.5%) are within noise. IS and OOS
signs differ for the Nasdaq-100. Verdict: **no edge, inconclusive.**

**What would change the verdict:** 20 years instead of 11, point-in-time membership lists (to remove survivorship), and a
larger IDX universe (quintiles of 8 names are noisy). None of those is free today.

## Connections (2026-11-27)
- **Residuals and pairs:** the hedge ratio of a pair is a regression slope, and the spread is its residual. The residual is what [[Cointegration and Pairs]] tests. Measured in [[2026-11-27 Time-series tests on IDX]]: only 4 of 18 linked IDX pairs were cointegrated on 2018-2023 and all 4 broke in 2024-2026. A short leg is also needed, which IDX retail cannot take.
- **Which series:** CAPM regresses returns, which are stationary. Regressing price levels risks a spurious fit. See [[Stationarity and Unit Roots]].
- **Residual risk:** `resid_vol` is the quantity in the [[Idiosyncratic Volatility Puzzle]], and the beta sort is the [[Low-Beta Anomaly]]. Both are re-tested on IDX in [[2026-11-27 Quant anomalies on IDX]] (check it for the result).
- **Moving beta:** a rolling window lags. [[Kalman Filter for Trading]] is the usual way to track a changing beta (hypothesis, not built here).
- **Noise in residuals:** residual returns cluster in volatility and have fat tails. Scale them by a trailing volatility before using [[Autocorrelation and Ljung-Box]], and check [[Fat Tails and Jarque-Bera]].
- **Use:** beta backs or vetoes position size and portfolio beta (IDX against `^JKSE`, US against QQQ/SPY, crypto against BTC). Never port a beta across markets. Measured in this note: no reliable beta-return slope on LQ45 or Nasdaq-100. Not a signal.
