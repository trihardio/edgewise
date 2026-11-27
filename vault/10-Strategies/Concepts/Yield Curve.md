---
type: concept
status: draft
family: Quant
aliases: ['Term spread', 'Curve inversion', '10y-3m spread', '2s10s', 'Re-steepening']
detector: edgewise.quant.macro:curve_slope, curve_inverted, resteepening
tags: [concept, quant, macro, rates]
source: claude
updated: 2026-11-25
---
# Yield Curve
## Definition
The yield curve is the US Treasury yield for each maturity. Its slope is the long yield minus the short yield, in
percentage points. Normally long yields are higher (positive slope). When short yields are higher the curve is
inverted. Short yields follow the policy rate. Long yields follow expected future policy rates plus a term premium. An
inverted curve says the market expects the policy rate to fall, which usually happens when growth weakens.
It is a recession signal with a long and variable lead. It is not a stock timing signal (see Measured).
## Objective detection rule
All values come from FRED, shifted by their release lag with `macro.known_on` (daily yields: 1 day).
- `slope_10y3m = DGS10 - DGS3MO`. `slope_10y2y = DGS10 - DGS2`.
- `inverted = slope < 0` (`macro.curve_inverted`).
- `re-steepening = not inverted today and inverted on at least one day in the last 365 days` (`macro.resteepening`).
- Decision at the close of day t. Entry at the next open. Never use the value dated t before t plus its lag.
## Parameters
| Name | Default | Notes |
|---|---|---|
| Long and short maturity | 10y and 3m | 10y and 2y is the common desk version |
| Inversion threshold | 0 pp | Some desks use monthly averages so one-day flickers do not count |
| Re-steepening lookback | 365 days | Chosen before looking; not tuned |
| FRED lag | 1 day | `macro.LAG_DAYS` |
## Variants and where schools disagree
- 10y minus 3m (used in the Estrella and Mishkin work and, as far as I know, the New York Fed recession probability
  model; I did not verify which spread the Fed page uses) against 10y minus 2y (used by most market commentary).
- Daily inversion against monthly or quarterly average inversion. Estrella and Trubin (2006) are summarised as saying a
  monthly or quarterly average inversion is meaningful even if slight (secondary summary, unverified).
- Whether inversion still works after QE and QT distorted the term premium. The 2022 to 2024 episode is the test case.
## Pitfalls
- Lead time is long and varies. In this data the first day of each inversion to the first recession month: 1989-05 to
  1990-08 (about 14 months), 2000-07 to 2001-04 (about 8), 2006-07 to 2008-01 (about 17), 2019-05 to 2020-03 (about 9, and
  the 2020 recession had a pandemic cause). The inversion that began 2022-10-26 lasted 782 days (to 2024-12-16) and
  FRED `USREC` shows no recession through 2026-10. Either the signal failed or it is very late. Do not claim which.
- Flicker: 1989 shows four separate spells of 25 to 42 days inside one episode. Count episodes, not days.
- Stocks usually keep rising during an inversion. Selling on inversion gave up gains in the sample below.
- `DGS3MO` starts in 1981-09 and S&P 500 bars are clean from 1982, so there are only five episodes. Say so.
- FRED shows the latest revision. Yields are not revised, so this matters little here.
## Evidence
- Estrella and Mishkin (1998), "Predicting U.S. Recessions: Financial Variables as Leading Indicators", Review of
  Economics and Statistics 80(1): 45-61. Out of sample, 1 to 8 quarters ahead: stock prices help at 1 to 2 quarters; beyond
  that the slope of the curve is the clear choice and usually works better alone than with other variables. Checked
  against the NBER working paper abstract (No. 5379) and RePEc listing, not the journal text.
- Estrella and Trubin (2006), "The Yield Curve as a Leading Indicator: Some Practical Issues", Federal Reserve Bank of New
  York, Current Issues in Economics and Finance 12(5). Practical guidance and a 12-month-ahead recession probability.
  The PDF is at newyorkfed.org (`ci12-5.pdf`); I read only the search summary, so details are (unverified).
- These papers predict recessions. Neither says the S&P 500 falls after inversion. That second step is what the test
  below checks, and it did not show up.
## Measured on Edgewise data (2026-11-25)
Script: `scripts/learn_fundamentals.py`. Numbers: `vault/10-Strategies/assets/concepts/learn-fundamentals.json`.
S&P 500 (`^GSPC`, Yahoo) forward return, open of the day after the signal to the open `h` days later, non-overlapping
samples. In-sample (IS) 1982-01 to 2013-04, out-of-sample (OOS) 2013-06 to 2026. Mean % for signal / not signal, then the
difference with a 95% bootstrap interval. Unconditional: 30 days +0.84% (64% up) IS, +1.01% (68% up) OOS.

| Signal and horizon | IS n (sig/not) | IS sig vs not | OOS n | OOS sig vs not | Verdict |
|---|---|---|---|---|---|
| 10y-3m inverted, 30d | 21/355 | +0.19 vs +0.88 (diff -0.69 [-2.3, +0.8]) | 37/124 | +1.77 vs +0.78 (+0.99 [-0.5, +2.4]) | no edge detected |
| inverted, 91d | 6/119 | -0.06 vs +2.46 | 13/40 | +4.40 vs +2.90 | inconclusive, small n |
| inverted, 182d | 3/60 | +3.71 vs +4.83 | 6/20 | +10.63 vs +4.93 | inconclusive, small n |
| inverted, 365d | 2/29 | -5.94 vs +10.65 | 4/9 | +18.36 vs +10.42 | inconclusive, small n |
| re-steepening, 30d | 79/297 | +0.60 vs +0.90 (-0.30 [-1.6, +0.9]) | 34/127 | +1.10 vs +0.98 (+0.12 [-1.6, +1.7]) | no edge detected |
| re-steepening, 91d to 365d | 28 to 6 / 97 to 25 | all intervals cover 0 | 9 to 1 | all intervals cover 0 | inconclusive, small n |

The 10y-2y curve gave the same picture (16 cells in all, none supported). The IS sign (inversion followed by weaker
returns) flipped in OOS (inversion followed by stronger returns). That is what small samples do. Hit rates in the 182 and
365 day rows are 0 to 100% on 2 to 6 observations; they carry no information.
Inversion episodes against NBER recessions (10y-3m, episodes of 20 days or more, 1982 on, from `USREC`): 4 episodes
(1989, 2000, 2006-07, 2019) were followed by a recession start within 24 months; the 2022 to 2024 one was not (so far).
Four of five is a small sample and the last one is open.
Regime today (snapshot 2026-11-25): 10y-3m +0.55 pp, not inverted; 10y-2y +0.29 pp, not inverted.
## Swing trader versus quarters
Nothing here is usable as a swing timing signal. It is context for a quarters-long view: an inverted or recently
un-inverted curve is a reason to expect late-cycle conditions, not a reason to sell this week.
## Data required
FRED `DGS10`, `DGS3MO`, `DGS2` (free, no key; cache in `data/cache/learn/fundamentals/`). `USREC` for outcomes only.
The Treasury's own daily CSV in `quant/rates.py` has the same par yields.
## Used by
- Regime context for the desk bots (see `macro.snapshot`). No strategy uses it.
- Related: [[Liquidity and Credit]], [[Real Yields and Gold]], [[Probability and Statistics for Trading]].

## Connections (2026-11-27)
- **Regimes:** "inverted" and "re-steepening" are hand-made states. See [[Regime Switching Models]] (hypothesis).
- **Trials and samples:** 16 cells, none supported, and only five inversion episodes. See [[Deflated Sharpe Ratio and Backtest Overfitting]] and [[Probability and Statistics for Trading]].
- **Spread series:** the slope is a spread of two yields. Whether it is stationary is a [[Stationarity and Unit Roots]] question; not run here.
- **Use:** quarters-long context, not a swing signal. Measured: no edge on the S&P 500 at 30 days, and small n beyond. It cannot back or veto an entry. US data; no IDX use.
