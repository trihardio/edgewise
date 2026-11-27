---
type: concept
status: draft
family: Quant
aliases: ['Linear Algebra', 'Covariance Matrix', 'PCA', 'Portfolio Variance']
detector: none (figure code in scripts/concept_figures.py:pca)
tags: [concept, quant, math]
source: claude
updated: 2026-11-24
---
# Linear Algebra for Trading

## Definition
Once you hold more than one position, risk is a matrix problem. Put T days of returns for N assets in a matrix R (T × N).
Everything about portfolio risk comes from its covariance matrix.

## The pieces you use
- **Covariance:** Σ = Rcᵀ Rc / (T − 1), with Rc = returns minus their column means. **Correlation** = Σ scaled so the diagonal is 1.
- **Portfolio variance:** with weights w, σ²_p = wᵀ Σ w. Two positions with correlation ρ: σ²_p = w₁²σ₁² + w₂²σ₂² + 2w₁w₂ρσ₁σ₂.
  When ρ is near 1 the cross term does not shrink: no diversification.
- **Eigen-decomposition / PCA:** Σ = Q Λ Qᵀ. The eigenvectors (columns of Q) are independent "factors"; each eigenvalue
  in Λ is that factor's variance. The first principal component (PC1) of a crypto or stock universe is usually "the
  market".
- **Effective number of bets** (one simple form): 1 / Σ sᵢ², with sᵢ = each eigenvalue's share of total variance.
- **Regression (OLS):** β = (XᵀX)⁻¹ Xᵀ y. With X = BTC (or the index) returns and y = a coin's (stock's) returns, β is
  the hedge ratio, and the residual is the part that is that asset's own.
- **Minimum-variance weights:** w ∝ Σ⁻¹ 1 (needs Σ invertible; shrink it when N is large next to T).

## Objective detection rule
Correlation clusters for risk: two positions are in the same cluster when their return correlation ≥
`config/risk.yaml → correlation.cluster_threshold` (0.7), and at most `max_positions_same_cluster` (3) are allowed.
**Gap (checked 2026-11-24):** nothing in `src/edgewise` reads these two keys yet, so the cluster limit is configured but
not enforced by `risk.check`.

## Pitfalls
- Correlations jump toward 1 in crashes, exactly when you need diversification.
- Σ estimated from few days is noisy; its inverse is noisier. Minimum-variance weights can be extreme.
- Use log returns, the same timestamps for every asset, and say the window.

## Measured (2026-11-24)
BTC, ETH, SOL, BNB, XRP, DOGE, ADA, AVAX, Binance spot, daily log returns, 2025-11-24 → 2026-11-23 (365 days):
- Mean pairwise correlation **0.81**. The lowest pair is **0.71**, already above the 0.7 cluster threshold.
- **PC1 = 83.3%** of the variance, PC2 = 4.5%. PC1 loads 0.33–0.36 on every coin, same sign: one market factor.
- Effective number of bets ≈ **1.4**.

What it means: a watchlist of these 8 coins is roughly one trade. Under `risk.yaml` they form one cluster (at most 3
positions), once the cluster check exists in code.

![[assets/concepts/crypto-correlation-pca.png]]

## Data required
Aligned return series for each asset.

## Used by
- The `risk.yaml` correlation-cluster limit (not yet enforced in code); the Portfolio Manager's risk monitor.

## Connections (2026-11-27)
- **Hedge ratio and spread:** OLS beta is the hedge ratio, and the eigen-decomposition is behind the Johansen test. See [[Cointegration and Pairs]]. Pair trades failed on IDX in [[2026-11-27 Time-series tests on IDX]].
- **Effective bets:** 1.4 effective bets in the crypto basket is the breadth in [[Fundamental Law of Active Management]]. More names that move together add no breadth.
- **Moving covariance:** a covariance that changes over time can be tracked with [[Kalman Filter for Trading]] (hypothesis).
- **Volatility inputs:** the diagonal of the covariance is a volatility. Scaling it to a target is [[Volatility Targeting and Managed Portfolios]].
- **Use:** the cluster limit (correlation 0.7, at most 3 per cluster) can veto a fourth correlated position. Measured for 8 large crypto coins (one cluster). Not measured for IDX or US lists, and the limit is not yet enforced in `risk.check` (see the note). Correlations rise in crashes; do not port a calm-period matrix.
