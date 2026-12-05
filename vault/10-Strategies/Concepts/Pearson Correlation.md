---
type: concept
status: draft
family: Quant
aliases: ['Pearson correlation', 'Correlation matrix', 'Pearson r', 'Return correlation', 'Correlation heat map']
detector: edgewise.quant.corr:build
tags: [concept, quant, correlation, risk, diversification]
source: claude
updated: 2026-12-05
---
# Pearson Correlation

## Definition
The Pearson coefficient r of two series is their covariance divided by the product of their standard deviations. It runs from -1 (they move
exactly opposite) to +1 (exactly together) and says how well a straight line through the scatter of one against the other fits.

$$r_{xy} = \frac{\sum_t (x_t-\bar x)(y_t-\bar y)}{\sqrt{\sum_t (x_t-\bar x)^2}\,\sqrt{\sum_t (y_t-\bar y)^2}}$$

In trading it is used on **returns**, never on price levels. Two trending prices correlate near +1 over any window because both climb, which says
nothing about how they move bar to bar (a spurious correlation of levels). On log returns $\ln(p_t/p_{t-1})$ the number is about co-movement.

Two uses: **risk** (two positions with r near +1 are one bet; the portfolio's volatility depends on the whole matrix) and **diversification or
pairs** (look for names that do not move together, or that move together until they do not: [[Cointegration and Pairs]]).

## Objective detection rule
What `src/edgewise/quant/corr.py` computes (Quant, Models, Correlation):
1. Closed bars at the chosen size (1m, 5m, 15m; daily for the IDX preset). The bar still forming is dropped.
2. A grid of timestamps (session dates for daily) where at least 60% of the symbols in play have a bar, so a single 24-hour market cannot define the window.
3. One-bar log returns on that grid, only where both closes exist and, intraday, where the grid rows are one bar apart. A missing bar is a missing
   return. **Nothing is forward-filled.** A night or a weekend is not a one-bar return.
4. The last N such rows; r per pair on the rows where both symbols have a return (pairwise complete); a cell needs at least N/2 shared returns, else it is blank.
5. A symbol whose last bar is older than max(3 bars, 15 minutes) is stale: left out of the live matrix and statistics. The "last session" view puts
   it back on the latest window most symbols shared and says it is not live.
6. Significance: the t test on r, $t = r\sqrt{(n-2)/(1-r^2)}$. The |r| above which p < 0.05 (two-sided) is $t_c/\sqrt{t_c^2+n-2}$ with $t_c$ the 97.5% point of Student t with n-2 degrees of freedom.

| n returns | 60 | 120 | 250 |
|---|---|---|---|
| \|r\| for p < 0.05 | 0.254 | 0.179 | 0.124 |

Checked in `tests/test_corr.py` (against `numpy.corrcoef` on aligned data, to 1e-12; gap handling; no forward fill; the critical values above).

## Parameters
| Name | Default | Notes |
|---|---|---|
| Bar size | 1m | 5m and 15m on the page; the IDX preset is daily |
| N (returns) | 120 | 60, 120 or 250 |
| Grid share | 60% | share of symbols that must have a bar for a row to count |
| Minimum shared returns | N/2 | below it the cell is blank |
| Stale after | max(3 bars, 15 min); 5 days for daily | a market that is shut or a feed that stopped |

## Variants and where schools disagree
- **Rolling vs exponentially weighted** (RiskMetrics-style): the second reacts faster and has no cliff when an old bar leaves the window; the page uses the plain window so the number can be recomputed by hand.
- **Spearman and Kendall** rank correlations are not moved by one outlier; return distributions have fat tails ([[Fat Tails and Jarque-Bera]]) so one jump can set a Pearson r. Not built.
- **Do correlations rise in crises?** A common claim, partly an artefact of measuring r on high-volatility windows (conditioning on large moves biases r up). Not tested here.
- **Dimension reduction:** the matrix is high-dimensional; the common factor behind it is what PCA finds (research note [[2026-12-05 Factor structure by PCA, measured]]).

## Pitfalls
- **Sampling error.** With n returns the standard error of r around 0 is about $1/\sqrt n$: with 120 returns a true zero reads between -0.18 and +0.18 one time in twenty. Most off-diagonal cells near 0.1 are noise. The page prints the critical |r|.
- **Non-synchronous closes.** A Jakarta close and a New York close the same date are 13 hours apart; the daily IDX view pairs them by calendar date and so understates the link of a US move that happens after Jakarta shut (it lands in the next Jakarta day).
- **Epps effect.** Measured correlation of two assets falls when the bar gets shorter: trades do not arrive at the same instants and bid-ask bounce adds noise. Stated in Epps (1979, *Journal of the American Statistical Association* 74(366): 291-298; I read only the catalogue entry and the Wikipedia article, not the paper). Measured here 2026-12-05 over the same 5 days: forex mean |r| 0.22 (1m), 0.37 (5m), 0.41 (15m); US ETFs and stocks 0.33, 0.36, 0.32 (flat; 125 to 1,945 returns). A 1-minute r is not the daily r.
- **Stale and forward-filled data.** Carrying the last price forward through a shut market gives zero returns, which pulls r toward 0 and invents a reading. Hence no forward fill and the stale rule.
- **Thin 1-minute bars.** Yahoo's AUD/USD had 195 of 391 minutes on Friday 2026-12-04; it falls out of the matrix at 1m (too few shared returns) and is in at 5m.
- **Correlation is not causation, and not a forecast.** It is unstable: the number on one window need not hold on the next.
- **One reading of a matrix.** 30 symbols make 435 pairs; at p < 0.05 about 22 will look significant with no relation at all.

## Data required
Closed bars of every symbol: Binance (crypto) and Yahoo Finance (the rest) through `load_ohlcv`; LSE Data first when `LSE_API_KEY` is set (`src/edgewise/data/lse.py`). `FX:USDMXN` is not in `config/universe/forex.yaml`, so `corr.py` asks Yahoo for `MXN=X` directly (marked as a shortcut in the code).

## Used by
- Quant, Models, Correlation page (`ui/src/quant/lab/Correlation.tsx`), route `GET /api/lab/corr/matrix`.
- Suggested: portfolio risk-monitor (correlation clusters, `config/risk.yaml`), trade-planner position-sizer (correlated positions are one risk).
- Related: [[Autocorrelation and Ljung-Box]] (correlation with its own past), [[CAPM and Beta]] (correlation times a volatility ratio), [[Random Walk]], [[Probability and Statistics for Trading]], [[Linear Algebra for Trading]].

## Sources
- Epps effect, definition and causes: https://en.wikipedia.org/wiki/Epps_effect ; catalogue entry for Epps 1979: https://katalog.dhi-paris.fr/vufind/Record/JST044029462 (checked 2026-12-05; the paper's full text was not opened)
- Measured numbers: `tests/test_corr.py` and the real-data runs of 2026-12-05 (this page, Saturday, so live = crypto only; the rest is Friday's session).
