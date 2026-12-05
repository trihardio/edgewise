---
type: research
date: 2026-12-05
markets: [crypto, forex, commodity, us, idx]
status: done
tags: [research, kalman, ema, filter, quant]
---

# Kalman filter vs EMA, measured (2026-12-05)

Rassam asked for the Kalman filter page ("recovers the true price from noisy ticks without lagging"). Concept note: [[Kalman Filter for Trading]].
Code: `src/edgewise/quant/kalman.py`, route `src/edgewise/api/lab_kalman.py`, page `ui/src/quant/lab/Kalman.tsx`, browser maths `kalmanmath.ts`,
tests `tests/test_kalman.py` and `ui/tests/kalmanmath.test.ts`.

**Question:** at the same noise reduction, does the Kalman level (local linear trend, Q and R fitted by maximum likelihood) lag the price less than an EMA?
**Short answer: not on real prices.** On 10 real series (1-minute and 1-second bars, five markets) and at 12 heavier-smoothing settings the Kalman level lags the
reference **more** than the EMA, and its one-step prediction of the next tick is **worse** (mean squared error 13 to 44% higher; all 22 bootstrap intervals above 1).
It lags less only when the series really contains a persistent trend (simulation: 0.00 bars against 2.07). No trading edge is claimed; this is about a smoother.

## Method
- **Filter.** State (level, trend), $x_t = Fx_{t-1} + w$, $w \sim N(0, q\,Q_s)$, $F=[[1,1],[0,1]]$, $Q_s=[[1/3,1/2],[1/2,1]]$; observation $y_t = \text{level}_t + v$, $v\sim N(0,r)$.
  $y = 10^4 \ln(p/p_0)$, basis points from the window's first price. The first two observations start it (level $y_1$, trend $y_1-y_0$, $P = r[[1,1],[1,2]]$). Fitted by L-BFGS-B on the innovations
  log-likelihood over $(\ln q, \ln r)$, three starts. Each row uses only bars up to that row.
- **Equal smoothness.** EMA $\alpha$ chosen (root find) so that the variance of one-step changes of the EMA equals that of the Kalman level, **in sample**. Checked out of sample: the ratio of the two variances was 0.97 to 1.03 on the tuned series (0.95 to 1.20 on the heavier ones; SPY at the heaviest level 1.20).
- **In sample / out of sample.** Q, R and $\alpha$ from the first half of each series; every number below from the second half. Series with overnight or weekend gaps (a gap = more than 3 bars and 3 hours) are cut into runs and filtered per run, never across a gap.
- **Delay** (bars). The shift k minimising mean$((\text{estimate}_t - \text{reference}_{t-k})^2)$, parabola through the minimum. Real data: the reference is a centred (two-sided) Gaussian smoother with the same smoothness; it uses the future, but only as a yardstick for timing, never as a signal. Simulation: the reference is the true level.
  The cross-correlation peak of the changes was measured too: it gives the same ordering on real data (Kalman larger) but is blind to the steady offset of an EMA on a ramp, so the delay above is the headline.
- **One-step prediction.** Kalman: the a priori level + trend. EMA: its value one bar earlier. Squared error against the next observation; ratio Kalman / EMA with a block bootstrap (blocks of 50 bars, 300 draws) 95% interval.
- **Data (closed bars; no LSE key set, so free sources):** Binance 1m for BTC, ETH, SOL over the last 5 days to 2026-12-05 (7,200 bars; 3,600 in sample / 3,600 out); Binance 1s for BTC and ETH, the last hour (3,703 bars); Yahoo 1m for EUR/USD (7,093), the gold future (6,531, rolls), NVDA, SPY (1,950 each, 5 sessions), BBCA (1,605). One week of dates; no regime comparison.

## Results on real prices, tuned Q and R (out of sample)
| Series | bars | q/r | EMA alpha | var ratio EMA/K | delay K | delay EMA | MSE K / EMA [95%] |
|---|---|---|---|---|---|---|---|
| BTC 1m | 7,200 | 0.67 | 0.79 | 1.01 | 0.21 | 0.16 | 1.24 [1.18, 1.27] |
| ETH 1m | 7,200 | 0.51 | 0.77 | 1.02 | 0.23 | 0.17 | 1.24 [1.20, 1.26] |
| SOL 1m | 7,200 | 0.41 | 0.75 | 0.97 | 0.26 | 0.21 | 1.20 [1.18, 1.23] |
| EUR/USD 1m | 7,093 | 0.20 | 0.66 | 0.99 | 0.34 | 0.30 | 1.16 [1.09, 1.24] |
| Gold 1m | 6,531 | 0.50 | 0.76 | 1.03 | 0.23 | 0.18 | 1.19 [1.17, 1.24] |
| NVDA 1m | 1,950 | 0.23 | 0.72 | 1.00 | 0.34 | 0.23 | 1.31 [1.22, 1.38] |
| SPY 1m | 1,950 | 0.26 | 0.71 | 0.98 | 0.35 | 0.24 | 1.27 [1.24, 1.33] |
| BBCA 1m | 1,605 | 0.007 | 0.37 | 0.98 | 1.21 | 0.96 | 1.17 [1.12, 1.21] |
| BTC 1s | 3,703 | 0.48 | 0.75 | 1.01 | 0.22 | 0.19 | 1.18 [1.11, 1.24] |
| ETH 1s | 3,703 | 0.55 | 0.76 | 1.02 | 0.21 | 0.17 | 1.20 [1.14, 1.27] |

MLE-tuned parameters smooth lightly (alpha 0.66 to 0.79 except BBCA), so the delays are a fraction of a bar. No tuned q or r sat on a bound.

## Heavier smoothing (Q scaled by 0.1, 0.01, 0.001, R kept; alpha re-matched in sample)
Delay in bars, Kalman / EMA, then the one-step MSE ratio:
| Series | x0.1 | x0.01 | x0.001 |
|---|---|---|---|
| BTC 1m | 0.60 / 0.43, 1.23 | 1.35 / 1.04, 1.34 | 2.55 / 2.05, 1.34 |
| ETH 1m | 0.65 / 0.48, 1.21 | 1.37 / 1.13, 1.25 | 2.55 / 2.24, 1.26 |
| EUR/USD 1m | 0.83 / 0.77, 1.13 | 1.78 / 1.54, 1.25 | 3.64 / 2.90, 1.44 |
| SPY 1m | 0.89 / 0.62, 1.32 | 1.76 / 1.17, 1.38 | 2.87 / 1.89, 1.36 |

Kalman's delay is larger in every one of the 22 real settings (10 tuned, 12 heavier) and the MSE interval is above 1 in all 22 (lowest lower bound 1.08).

## Simulation with a known truth (20 seeds each, 6,000 steps, first 3,000 to fit, last 3,000 to score; R = 4)
| Truth | delay K | delay EMA | RMSE vs truth K | RMSE EMA | Kalman better on delay | on RMSE |
|---|---|---|---|---|---|---|
| Local linear trend (q = 0.02), the filter's own model | 0.00 | 2.07 | 1.11 | 21.9 | 20 of 20 | 20 of 20 |
| Random walk, no trend | 1.34 | 1.41 | 1.40 | 1.29 | 20 of 20 (by 0.07 bars) | 0 of 20 |

On the trend truth the filter recovers q = 0.021 and r = 4.0 (truth 0.02 and 4); the EMA's 2.07 bars is its textbook ramp delay $(1-\alpha)/\alpha$ at alpha 0.325. With no trend the filter pays 8% in error for a trend it does not need.

## Reading
- A Kalman local linear trend is Holt's smoother with gains picked by likelihood. Its edge over an EMA is a trend term: zero delay on a steady ramp. That helps when trends persist and hurts when they do not.
- 1-minute and 1-second prices here behave like a random walk plus microstructure noise (bid-ask bounce makes consecutive changes slightly opposite), so extrapolating a fitted trend adds error: the trend term was a cost, not a gain, in all 22 settings. (The bounce explanation is my reading; I did not test it separately.)
- So on the page the filter is a denoiser with a fitted, visible gain, and the sliders show the trade between smoothness and lag. It is not a way to see price "without lagging": any smoother that uses only past ticks delays a turn, and one with a trend term overshoots after it.

## Not done / limits
- One week of 1-minute data (Dec 2026) and one hour of 1-second data; no other regime, no daily bars, no IDX beyond BBCA, no memecoins.
- Gaussian likelihood; real ticks have fat tails, so the tuned R is influenced by outliers. A robust (Student-t) filter was not tried.
- The heavier-smoothing runs scale Q only; they are a diagnostic, not a tuned alternative. A Holt smoother with its two parameters tuned to minimise one-step error (rather than likelihood) was not tried and may do better than either.
- The delay yardstick for real data is a two-sided smoother; another yardstick moves the absolute delays, but the Kalman-against-EMA ordering also held on the cross-correlation measure.
- The analysis script lives in the session scratch folder, not in the repo.
