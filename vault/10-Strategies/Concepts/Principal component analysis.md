---
type: concept
status: draft
family: Quant
aliases: ['Principal components', 'Factor structure', 'Absorption ratio', 'Marchenko-Pastur edge', 'Scree plot']
detector: edgewise.quant.pca:decompose, analyse (browser side: ui/src/quant/lab/pcamath.ts)
tags: [concept, quant, factors, correlation, risk]
source: claude
updated: 2026-12-05
---
# Principal component analysis

## Definition
**Principal component analysis (PCA)** takes the daily returns of N assets and finds N new series, the **components**, that
are uncorrelated with each other and ordered by how much of the total movement each one carries. PC1 is the direction in
which the cloud of days is longest, PC2 the longest direction at right angles to PC1, and so on. Each component is a recipe
(its **loadings**, one per asset) and each day has a **score** on it. The share of variance on a component is its
eigenvalue divided by the sum of all eigenvalues.

For an equity basket PC1 is "the market": every loading has the same sign. For the US Treasury curve the first three
components are the textbook level, slope and curvature (Litterman and Scheinkman, 1991). PCA describes how a set of assets
moved together in the past. It is a risk and concentration tool. It makes no forecast and shows no edge. Linear algebra
background: [[Linear Algebra for Trading]]; the factor-model view: [[Factor Models]].

## Objective detection rule
Implemented in `edgewise.quant.pca` (decomposition, alignment, rolling share) and `ui/src/quant/lab/pcamath.ts` (the
three-factor sandbox). All of it uses closed daily bars.

1. Daily log returns in percent, on the days **every** series has a close. Nothing is forward-filled: a missing day is dropped
   for all series and counted. The return after a dropped day spans the gap for every series alike.
2. **Correlation PCA**: standardise every column (unit variance), then the eigen-decomposition of the correlation matrix.
   Eigenvalues add up to N. **Covariance PCA**: centred columns only; eigenvalues are in the data's own units squared.
3. Eigenvalues descending. Each eigenvector is sign-fixed so its largest-magnitude loading is positive (the sign of a
   component is arbitrary).
4. **Noise edge** (Marchenko and Pastur, 1967): for N series over T days of independent, thin-tailed noise, the eigenvalues of
   the correlation matrix stay under (1 + sqrt(N/T))^2. A component above it carries more than chance would. The count of
   components above the edge is always taken on the correlation matrix.
5. **Absorption ratio**: the PC1 share of variance in each trailing 252-observation window (Kritzman, Li, Page and Rigobon,
   2011, who used several leading eigenvectors; Lemma shows PC1 only).
6. **Stability check**: the same decomposition on the first and the second half of the sample, and the cosine between the
   two halves' loading vectors (1 = the same direction).
7. **PC1 against the equal-weight basket**: the correlation of PC1 scores with the plain average return of the assets.
8. **Fit to my data** (the page's sliders): the top three eigenvalues each minus the mean of the unused ones (the noise), the
   maximum-likelihood factor model of Tipping and Bishop (1999), rescaled so the three add to 3.65. Only the ratios come from
   the data.

## Parameters
| Name | Default | Notes |
|---|---|---|
| History | 5 years of daily bars | up to the last closed day (UTC) |
| Method | correlation; covariance for the Treasury curve | covariance suits series in one unit |
| Absorption window | 252 observations | days every series traded, so not a calendar year for 24-hour markets |
| Absorption step | 5 observations | the last window is always included |
| Minimum cover (single-market baskets) | 99% of the basket's days | a late listing is left out and named |
| Minimum common days | 60 | fewer says nothing about structure |
| Components returned | 3 (loadings, scores) | all eigenvalues are returned |

## Variants and where schools disagree
- **Correlation or covariance.** Covariance PCA lets the most volatile assets decide the first components. Correlation PCA
  treats every asset alike. For one-unit series such as yield changes covariance is the usual choice.
- **How many components to keep.** Rules: the Kaiser rule (eigenvalue above 1 in correlation PCA, too generous), a scree
  elbow (subjective), the Marchenko-Pastur edge (used here), parallel analysis. They disagree on borderline components.
- **Absorption ratio.** Kritzman et al. use the top fifth of the eigenvectors, not PC1 alone; the PC1 version is simpler and
  moves the same way when one factor dominates.
- **Rolling or full sample.** A rolling window shows the structure changing; a full sample hides it behind one number.

## Pitfalls
- **Fat tails and volatility clustering break the noise edge.** The edge assumes independent days with finite fourth moment.
  Real returns have neither, so a component only just above the edge is weak evidence (see [[Fat Tails and Jarque-Bera]]).
- **Asynchronous closes.** Cross-asset daily returns use closes hours apart (IDX about 09:00 UTC, US about 21:00 UTC, crypto
  at 00:00 UTC). That understates the true co-movement and lowers PC1.
- **Dropped days.** Intersecting the dates keeps the arithmetic honest but cuts the sample; with crypto in a basket every
  weekend drops.
- **One odd series can become a component.** With the 1-month Treasury bill in the curve, PC2 was that bill alone (loading
  0.98); the curve page leaves the 1-month point out for that reason.
- **Corporate actions.** One day with a 28% move in ADRO (2024-11-29) sits in the IDX basket; the likely cause is the
  AADI spin-off, not checked against an exchange notice.
- **Components rotate when their eigenvalues are close.** PC2 and PC3 with similar variance can swap or mix between samples
  (the half-sample cosine falls). Judge the pair together.
- **Descriptive, not predictive.** A high PC1 share says assets moved together; it does not say what happens next.

## Data required
Daily closes for every series, all on closed bars: Yahoo Finance (stocks, indexes through ETFs, futures, FX), Binance
(crypto), the US Treasury's own par yield curve file (rates). LSE Data is used first for bars when installed and keyed.
Futures are the continuous front month, so returns include the jump at each roll.

## Measured
2026-12-05, data to 2026-12-04, no edge claimed. Details and the tests: [[2026-12-05 Factor structure by PCA, measured]].
- IDX LQ45 (37 of 45 names, 1,192 days): PC1 23.6%, PC2 7.6%, PC3 5.4%; PC1 share ranged 14% to 36% over 252-day windows.
- US Treasury curve, 3 months to 30 years (covariance): level 82.0%, slope 10.4%, curvature 4.0%.

## Used by
- The Quant, Models, PCA page (`ui/src/quant/lab/Pca.tsx`), API `/api/lab/pca/*`.
- [[Factor Models]], [[Linear Algebra for Trading]], [[Yield Curve]], [[Combining Signals and Confluence]] (how many of a set of
  confluences are really one factor), [[Value at Risk and Expected Shortfall]] (concentration in one factor widens tails).
- Not the orderflow idea [[Absorption]]; the absorption ratio here is a variance share.
