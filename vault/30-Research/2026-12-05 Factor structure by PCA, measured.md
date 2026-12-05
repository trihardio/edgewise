---
type: research
status: done
tags: [research, quant, pca, factors, idx, treasury, crypto, risk]
source: claude
updated: 2026-12-05
---
# Factor structure by PCA, measured

Built with the Quant, Models, PCA page ([[Principal component analysis]]). Question from Rassam's brief: how much of an IDX
basket's variance sits on one factor, is that stable over time, and does the US Treasury curve show level, slope and
curvature. This is description, not a test of an edge: nothing here says what a price does next, and no strategy is graded.

## Method in one paragraph
Daily log returns (yield changes in basis points for the curve) over the five years to 2026-12-04, closed bars only, on the days
every series has a close, nothing forward-filled. Correlation PCA unless stated. Noise edge (1 + sqrt(N/T))^2 on the
correlation matrix. Absorption ratio = PC1 share in each trailing 252-observation window. Stability = the same decomposition on
the first and second half of the sample (split at the middle day), with the cosine between each half's loading vectors.
The first half is only a reference here: nothing was fitted on it and then judged on the second, so there is no held-out
claim, only a comparison of two periods.

## IDX blue chips (LQ45, the list in config/universe/lq45.csv)
- 37 of 45 names kept, 1,192 common days (2021-12-07 to 2026-12-04). 1,200 days had at least one close; 7 were dropped
  where a kept name had none. Left out for trading on under 99% of the days (late listings): AADI, ADMR, AMMN, CUAN, GOTO,
  MBMA, NCKL, PGEO.
- **PC1 explains 23.6% of the variance**, PC2 7.6%, PC3 5.4%, top three 36.6%. Covariance PCA: 24.6%, 7.1%, 6.2%.
- All 37 PC1 loadings are positive (0.12 to 0.22) and PC1 scores correlate 0.985 with the equal-weight basket return: PC1 is
  the market.
- Four components stand above the noise edge (eigenvalue 1.38, a 3.7% share); the fourth is just over it (3.9%) and the fifth
  (3.5%) just under, so read "three, perhaps four".
- **Not stable in size.** The rolling 252-day PC1 share ranged **14.3%** (window ending 2024-05-16) to **36.4%** (the latest
  window, ending 2026-12-04, also the highest). By calendar year, PC1 share of that year alone: 2022 16.9%, 2023 15.8%, 2024
  18.1%, 2025 23.0%, 2026 38.6% (mean pairwise correlation 0.13, 0.11, 0.15, 0.19, 0.36, with a plain correlation matrix as an
  independent check).
- **Stable in direction, partly.** First half (to 2024-06-10) PC1 held 15.6%, second half 29.0%. The PC1 loading vectors of
  the two halves agree at cosine 0.94; PC2 0.62; PC3 0.12 (PC3 does not carry over).
- Reading for risk: the same basket was about twice as concentrated in one factor in 2026 as in 2023. A portfolio of "diversified"
  LQ45 names carries less diversification now than the long-run average (0.21 mean pairwise correlation) suggests. That is a
  statement about the past two years; it says nothing about the next.

## US Treasury curve (par yields, 3 months to 30 years, 10 maturities)
- 1,248 days of daily changes, covariance PCA: **PC1 82.0% (level), PC2 10.4% (slope), PC3 4.0% (curvature)**, top three 96.5%.
  The names come from the loadings' sign changes: none (all same sign), one (short against long), two (ends against middle).
- Correlation PCA: 73.9%, 14.5%, 6.9% (95.4%).
- Stable: half-sample cosines 0.997, 0.989, 0.949; PC1 share 81.6% then 83.5%; rolling PC1 share 79.8% to 88.1%.
- **The 1-month bill breaks it.** With it included (11 maturities) the covariance PCA gave 73.7%, 10.2%, 9.3% and PC2 was the
  1-month bill alone (loading 0.98): a bill-supply effect, not the slope. The page leaves it out and says so. This was a choice made after
  seeing the result, so the 82/10/4 split is the cleaned curve, not an untouched one.
- Compared with the literature: a Federal Reserve Bank of Atlanta review of Litterman and Scheinkman (1991) says their level
  factor took about 89.5% of yield-change variation. That is a secondary source and an older sample; this window's 82% is lower. A guess at why (not tested):
  the 2022-23 policy-rate moves loaded the short end.

## Other datasets (correlation PCA)
| Dataset | N | Days | PC1 | PC2 | PC3 | Top 3 | Above noise | Rolling PC1 range |
|---|---|---|---|---|---|---|---|---|
| US large caps (hand-picked 20) | 20 | 1,254 | 32.0% | 13.6% | 9.5% | 55.2% | 3 | 18.0% to 49.4% |
| Crypto majors (10 on Binance) | 10 | 1,825 | 69.2% | 7.7% | 4.8% | 81.8% | 1 | 53.5% to 80.6% |
| Cross-asset (11) | 11 | 1,160 | 30.2% | 14.3% | 12.6% | 57.2% | 3 | 27.8% to 36.8% |
| Three IDX names (BBCA, BBRI, TLKM) | 3 | 1,199 | 64.7% | 22.0% | 13.3% | 100% | 1 | n/a |

- US large caps: PC1 share fell from 39.3% (first half) to 25.2% (second); the opposite direction from IDX.
- Crypto: PC1 is about 70% in both halves (69.8% and 70.3%), the most stable and the most concentrated basket.
- Cross-asset: 665 of 1,826 calendar days dropped because at least one market was shut (weekends of crypto included); the
  asynchronous closes (IDX about 09:00 UTC, US about 21:00 UTC) pull measured correlations down.

## What was tested and what was not
- Python tests (19) check the decomposition against numpy's SVD, the sign rule, recovery of planted factors, the
  noise edge on pure noise (top eigenvalue at most 1.009 times the edge over 40 seeds; for 30 series over 1,500 days 2 of 40 seeds
  poked above it), alignment without forward fill, and the routes with faked bars. Four mutations (wrong edge, no sign
  fix, forward fill, differencing after dropping holes) each made a test fail.
- TypeScript tests (11) check the Jacobi solver on known matrices, that explained variances add to 1, that the seeded cloud
  is reproducible, and the fit of the sliders to eigenvalues.
- Not checked: LSE Data bars (no key; the code falls back to Yahoo and Binance), the cause of ADRO's 28% day on 2024-11-29,
  the Litterman and Scheinkman figures in the original paper, and the page in a browser (done at wiring).
- Sources: Yahoo Finance (adjusted closes), Binance, US Treasury. Volume and page of the 1991 paper not confirmed.

## Links
[[Principal component analysis]], [[Linear Algebra for Trading]], [[Factor Models]], [[Yield Curve]],
[[2026-11-26 IDX sector contribution to index moves]], [[2026-11-27 Time-series tests on IDX]].
