---
type: research
status: draft
market: idx
tags: [research, idx, anomalies, factors, confluence, sizing, overfitting]
source: claude
updated: 2026-11-27
---
# Quant anomalies on IDX (2026-11-27)

Rassam asked which published quant anomalies hold on IDX and can back a confluence on the trend strategies. Ten
anomalies were measured on liquid IDX stocks, in-sample and out-of-sample apart, both as a long-only cross-sectional
sort and as a filter on the saved trades of five trend strategies. Nothing here is "profitable": these are candidates.

## Verdict
- **Not one anomaly holds as a long-only stock pick after costs.** Every top quintile loses or breaks even net of the
  0.6% round trip at 5 and 20 sessions. The spreads below are relative to the liquid-universe average, not an absolute
  edge.
- **The one relative effect that holds IS and OOS is the [[High-Volume Return Premium]]** (weekly, one-day volume shock
  vs the 50-session average). The high-volume quintile beats the universe by +0.33% (t 1.9) IS and +0.31% (t 1.9) OOS
  over 5 sessions, and by +0.58% (t 2.1) / +0.81% (t 1.9) over 20. The low-volume quintile lags by -0.38% (t -3.2) /
  -0.27% (t -2.4). OOS significance is borderline. As a trade filter it did not pass the in-sample rule.
- **Fails, IS or OOS:** [[Short-Term Reversal]], [[MAX Effect (Lottery Stocks)]], [[Idiosyncratic Volatility Puzzle]],
  [[Amihud Illiquidity]], [[52-Week High Anchoring]] (IS +2.75% at 60 sessions, t 2.1; OOS +0.12%),
  [[Time-Series Momentum]] on IHSG and per stock, [[Turn-of-the-Month Effect]] and day of week.
- **Reverses against the US literature:**
  - *Short-term reversal:* IDX losers keep losing. The weekly loser quintile lags by -0.57% over 20 sessions IS (t -2.1)
    and by -0.49% OOS (t -1.4). Trend entries after a strong week are the better ones (below).
  - *MAX and IVOL as trade filters:* trend entries in high-MAX, high-IVOL stocks do better in sample, the opposite of
    Bali-Cakici-Whitelaw and Ang et al. MAX and IVOL also flip sign OOS in the cross-section.
  - *IHSG time-series momentum:* the months after a positive 12-month IHSG return were worse IS (-0.37% vs +1.05%).
- **Confluence that held OOS: 12-month return over 26.9%** (per-stock 12-0 [[Time-Series Momentum]]):
  `roc(close, 252) > 26.9`. OOS expectancy rose in all five strategies, with 25-30% fewer trades. Demo return:
  - 52-Week High Hold v4: +122% → +152%
  - 52-Week High Hold v6: +98% → +142%
  - Calm Uptrend v2: +39% → +56%
  - 52-Week High Hold Alt v3: +46% → +46%, flat
  - Elliott Wave 3 v8: +34% → +16%, lower, so it does not apply there
- **Partial: 5-session gain over 4.94%** (`roc(close, 5) > 4.94`, continuation, the reverse of reversal). It helps
  the 52-Week family OOS. It wrecks Calm Uptrend: 53 of 291 trades kept, demo -6%.
- **[[Volatility Targeting and Managed Portfolios]] sizing does not pay here.** Under the 1% risk ceiling it cut the
  OOS demo return in 4 of 5 strategies. Calm Uptrend v2 is the exception (+39% → +52%).
- **[[Deflated Sharpe Ratio and Backtest Overfitting]]:** no strategy reaches DSR 0.95 once the trials actually run are
  counted (26 to 67). The OOS Sharpe ratios are within what the best of that many tries gives by chance.

## Data and method
- **Prices:** `quantlab/ohlcv.pkl`, Yahoo daily auto-adjusted bars for the 837 current IDX listings (cached by another
  agent; read-only), on the IHSG session calendar from `macro.pkl`, 2016-06-01 to 2026-11-25. Sanity check: no zero
  opens or closes. 8.7% of stock-days have zero volume: their value traded counts as missing, not as zero.
- **Liquid universe:** median daily value traded ≥ Rp 5 bn over the trailing 250 sessions (min 200), computed at each
  date from past bars only. Median 77 stocks in IS months and 128 in OOS months.
- **Survivorship:** delisted stocks are missing. That biases return levels upward; the effect on spreads is unknown.
- **Signals:** read at the close of the decision day from bars up to that close. Entry is the next open, exit the close
  h sessions after the decision.
- **Costs:** net = gross - 0.6% (0.40% fees + 2 × 10 bps). Tick size is not modelled.
- **(a) Cross-section:** quintiles in the liquid set, rebalanced monthly at the month-end close (weekly every 5 sessions
  where marked). Q1 = lowest feature value, Q5 = highest; U = equal-weighted universe mean. t-stats are Newey-West,
  lags = ceil(h / step).
- **(a) Split:** IS = rebalance dates whose exit is on or before 2023-12-29 (no label overlap into OOS); OOS =
  rebalance dates from 2024-01-01.
- **(b) Confluence:** the saved trades of the latest All IDX batch of each strategy (per-stock files under
  `data/results/api/batch/`, junk filter on): 52-Week High Hold v4 `6bc7d5b6f0d4`, v6 `b656c0efbe8d`,
  Alt v3 `a368c8ae81b1`, Calm Uptrend v2 `45f6ed64038e`, Elliott Wave 3 v8 `37ce3204d1e1`. 4,389 trades in total
  (10 dropped: entry date not an IHSG session). Entry/open alignment check: median ratio 1.001 (the 10 bps slip); 99.2%
  of trades are within 0.5%.
- **(b) Feature and split:** each feature is read at the signal bar, the session before the entry open. The IS/OOS split
  is the batch's own: the first 70% of each stock's bars, so it is not the calendar split of (a).
- **(b) Demo account:** `edgewise.backtest.batch.demo_account` (Rp 100 M, risk.yaml limits). Its OOS figure for v4
  (+122.22%) matches the saved job.
- **Definitions** (verified by web search where noted):

| # | Anomaly | Paper | Definition used here | Long-only leg the paper favours |
|---|---|---|---|---|
| 1 | Short-term reversal | Jegadeesh (1990) *JF* 45(3); Lehmann (1990) *QJE* 105(1) | `roc(close,5)` (weekly, Lehmann), `roc(close,21)` (monthly, Jegadeesh) | past losers (Q1) |
| 2 | MAX | Bali, Cakici, Whitelaw (2011) *JFE* 99(2) 427-446 (verified) | highest daily return of the last 21 sessions, `highest(roc(close,1),21)` | low MAX (Q1) |
| 3 | IVOL | Ang, Hodrick, Xing, Zhang (2006) *JF* 61(1) 259-299 (verified; paper uses FF3 residuals) | std of residuals of daily stock returns on IHSG returns over 60 sessions (CAPM residual; no FF factors exist for IDX here) | low IVOL (Q1) |
| 4 | Amihud | Amihud (2002) *JFM* 5(1) | mean over 60 sessions of abs(daily %) / Rp bn traded, zero-volume days skipped | illiquid (Q5) |
| 5 | 52-week high | George, Hwang (2004) *JF* 59(5) 2145-2176 (verified) | close / highest close of 252 sessions | near the high (Q5) |
| 6 | TSMOM | Moskowitz, Ooi, Pedersen (2012) *JFE* 104(2) | sign of the 12-month return (12-0, the paper's lookback) and 12-1; IHSG monthly, per stock | positive past return |
| 7 | Vol-managed | Moreira, Muir (2017) *JF* 72(4) 1611-1644 (verified: weight ∝ 1 / last month's realised variance) | trade risk × clip((target / σ20)^p), p = 1 or 2, σ20 = 20-session realised vol of the stock or IHSG, target = IS median | n/a |
| 8 | High-volume premium | Gervais, Kaniel, Mingelgrin (2001) *JF* 56(3) 877-919 (citation verified; the exact 50-day design was not confirmed from the full text) | volume / prior 50-session average (one day), 5-day average / prior 50, and the volume rank in 50 sessions | high volume (Q5) |
| 9 | Calendar | Ariel (1987) *JFE* 18(1); Lakonishok, Smidt (1988) *RFS* 1(4) | turn of the month = last session + first 3 sessions (Lakonishok-Smidt window); weekday means | TOM days |
| 10 | DSR | Bailey, López de Prado (2014) *JPM* 40(5) 94-107 (citation verified; formula as in the SSRN preprint, not re-read this session) | see section 10 | n/a |

Journal details not marked "verified" are from memory and were not re-checked in this session.

## (a) Cross-sectional sorts, liquid IDX, net of costs (% per trade)
Read this way: **Q5-U** is the high-feature quintile minus the universe average on the same dates. A long-only use
needs the paper's favoured leg to beat U in both periods, and its net return to be above zero.

**rev5** (literature long leg: Q1 low)

| h | period | months/weeks | stocks | universe net | Q1 net | Q1-U (t) | Q5 net | Q5-U (t) |
|---|---|---|---|---|---|---|---|---|
| 5 | IS | 71 | 77 | -0.22 | -0.37 | -0.15 (-0.4) | +0.28 | +0.49 (+0.7) |
| 5 | OOS | 34 | 128 | -0.22 | -0.30 | -0.08 (-0.1) | -0.10 | +0.12 (+0.3) |
| 20 | IS | 70 | 77 | -0.53 | -0.86 | -0.33 (-0.6) | -0.03 | +0.50 (+0.6) |
| 20 | OOS | 33 | 128 | -0.21 | -0.66 | -0.45 (-0.5) | -0.15 | +0.06 (+0.1) |
| 60 | IS | 69 | 77 | -1.06 | -1.38 | -0.32 (-0.4) | +0.39 | +1.45 (+1.4) |
| 60 | OOS | 32 | 128 | +2.23 | +3.62 | +1.39 (+1.1) | +1.00 | -1.23 (-1.4) |

**rev5_weekly** (literature long leg: Q1 low)

| h | period | months/weeks | stocks | universe net | Q1 net | Q1-U (t) | Q5 net | Q5-U (t) |
|---|---|---|---|---|---|---|---|---|
| 5 | IS | 291 | 77 | -0.73 | -0.93 | -0.19 (-1.7) | -0.50 | +0.23 (+1.2) |
| 5 | OOS | 137 | 128 | -0.79 | -0.95 | -0.16 (-0.9) | -0.69 | +0.10 (+0.6) |
| 20 | IS | 288 | 77 | -0.82 | -1.39 | -0.57 (-2.1) | -0.65 | +0.17 (+0.6) |
| 20 | OOS | 134 | 128 | -0.50 | -0.99 | -0.49 (-1.4) | -0.14 | +0.37 (+0.7) |
| 60 | IS | 280 | 77 | -1.09 | -1.69 | -0.61 (-1.2) | -1.33 | -0.24 (-0.6) |
| 60 | OOS | 126 | 127 | +1.93 | +1.80 | -0.13 (-0.2) | +1.63 | -0.30 (-0.3) |

**rev21** (literature long leg: Q1 low)

| h | period | months/weeks | stocks | universe net | Q1 net | Q1-U (t) | Q5 net | Q5-U (t) |
|---|---|---|---|---|---|---|---|---|
| 5 | IS | 71 | 77 | -0.22 | -0.32 | -0.10 (-0.3) | -0.54 | -0.33 (-1.0) |
| 5 | OOS | 34 | 128 | -0.22 | +0.36 | +0.58 (+1.5) | +0.11 | +0.33 (+0.8) |
| 20 | IS | 70 | 77 | -0.53 | -0.76 | -0.22 (-0.4) | -0.98 | -0.44 (-1.1) |
| 20 | OOS | 33 | 128 | -0.21 | -0.26 | -0.04 (-0.1) | +1.57 | +1.78 (+2.3) |
| 60 | IS | 69 | 77 | -1.06 | -1.51 | -0.45 (-0.6) | -1.25 | -0.19 (-0.2) |
| 60 | OOS | 32 | 128 | +2.23 | +3.55 | +1.31 (+0.9) | +2.25 | +0.02 (+0.0) |

**max21** (literature long leg: Q1 low)

| h | period | months/weeks | stocks | universe net | Q1 net | Q1-U (t) | Q5 net | Q5-U (t) |
|---|---|---|---|---|---|---|---|---|
| 5 | IS | 71 | 77 | -0.21 | -0.39 | -0.19 (-0.7) | -0.67 | -0.47 (-1.6) |
| 5 | OOS | 34 | 128 | -0.22 | -0.50 | -0.28 (-0.7) | +0.19 | +0.41 (+0.8) |
| 20 | IS | 70 | 77 | -0.51 | -0.87 | -0.37 (-0.7) | -1.34 | -0.83 (-2.0) |
| 20 | OOS | 33 | 128 | -0.21 | -0.90 | -0.69 (-0.9) | +0.99 | +1.20 (+1.3) |
| 60 | IS | 69 | 77 | -1.00 | -0.99 | +0.01 (+0.0) | -2.18 | -1.18 (-1.4) |
| 60 | OOS | 32 | 128 | +2.23 | +1.12 | -1.11 (-0.7) | +4.46 | +2.23 (+1.0) |

**ivol60** (literature long leg: Q1 low)

| h | period | months/weeks | stocks | universe net | Q1 net | Q1-U (t) | Q5 net | Q5-U (t) |
|---|---|---|---|---|---|---|---|---|
| 5 | IS | 71 | 77 | -0.22 | -0.41 | -0.19 (-0.8) | -0.52 | -0.30 (-0.9) |
| 5 | OOS | 34 | 128 | -0.22 | -0.44 | -0.22 (-0.5) | +0.23 | +0.45 (+0.9) |
| 20 | IS | 70 | 77 | -0.53 | -0.69 | -0.15 (-0.4) | -1.47 | -0.93 (-1.6) |
| 20 | OOS | 33 | 128 | -0.21 | -0.69 | -0.48 (-0.5) | +0.85 | +1.07 (+0.8) |
| 60 | IS | 69 | 77 | -1.06 | -0.23 | +0.84 (+1.0) | -3.24 | -2.18 (-1.8) |
| 60 | OOS | 32 | 128 | +2.23 | +1.04 | -1.19 (-0.7) | +3.80 | +1.57 (+0.6) |

**amihud60** (literature long leg: Q5 high)

| h | period | months/weeks | stocks | universe net | Q1 net | Q1-U (t) | Q5 net | Q5-U (t) |
|---|---|---|---|---|---|---|---|---|
| 5 | IS | 71 | 77 | -0.19 | -0.67 | -0.48 (-2.0) | +0.01 | +0.19 (+0.3) |
| 5 | OOS | 34 | 127 | -0.20 | -0.31 | -0.11 (-0.5) | +0.01 | +0.21 (+0.7) |
| 20 | IS | 70 | 76 | -0.50 | -1.01 | -0.51 (-1.5) | -0.78 | -0.28 (-0.3) |
| 20 | OOS | 33 | 127 | -0.22 | -0.85 | -0.63 (-1.9) | +0.35 | +0.57 (+0.9) |
| 60 | IS | 69 | 76 | -1.05 | -1.17 | -0.13 (-0.1) | -2.87 | -1.83 (-1.4) |
| 60 | OOS | 32 | 127 | +2.18 | +0.08 | -2.09 (-3.1) | +2.72 | +0.54 (+0.4) |

**h52** (literature long leg: Q5 high)

| h | period | months/weeks | stocks | universe net | Q1 net | Q1-U (t) | Q5 net | Q5-U (t) |
|---|---|---|---|---|---|---|---|---|
| 5 | IS | 71 | 76 | -0.20 | -0.03 | +0.17 (+0.4) | +0.07 | +0.27 (+0.4) |
| 5 | OOS | 34 | 128 | -0.25 | -0.02 | +0.24 (+0.5) | -0.49 | -0.24 (-0.8) |
| 20 | IS | 70 | 75 | -0.29 | -0.45 | -0.16 (-0.2) | +0.63 | +0.92 (+1.0) |
| 20 | OOS | 33 | 128 | -0.22 | -0.08 | +0.14 (+0.1) | +0.41 | +0.63 (+0.8) |
| 60 | IS | 69 | 75 | -0.70 | -2.55 | -1.85 (-1.1) | +2.05 | +2.75 (+2.1) |
| 60 | OOS | 32 | 128 | +2.24 | +4.20 | +1.97 (+0.7) | +2.36 | +0.12 (+0.1) |

**mom12_1_xs** (literature long leg: Q5 high)

| h | period | months/weeks | stocks | universe net | Q1 net | Q1-U (t) | Q5 net | Q5-U (t) |
|---|---|---|---|---|---|---|---|---|
| 5 | IS | 71 | 76 | -0.17 | -0.01 | +0.16 (+0.5) | -0.56 | -0.39 (-1.1) |
| 5 | OOS | 34 | 128 | -0.25 | -0.13 | +0.12 (+0.3) | +0.03 | +0.28 (+0.5) |
| 20 | IS | 70 | 76 | -0.44 | -0.10 | +0.34 (+0.6) | -0.88 | -0.43 (-0.8) |
| 20 | OOS | 33 | 128 | -0.22 | -0.29 | -0.07 (-0.1) | +0.67 | +0.90 (+0.8) |
| 60 | IS | 69 | 76 | -0.90 | -2.21 | -1.31 (-1.1) | -2.14 | -1.24 (-1.4) |
| 60 | OOS | 32 | 128 | +2.22 | +0.83 | -1.39 (-1.0) | +5.74 | +3.53 (+1.1) |

**tsmom12_1_sign** (literature long leg: Q5 high)

| h | period | months/weeks | stocks | universe net | Q1 net | Q1-U (t) | Q5 net | Q5-U (t) |
|---|---|---|---|---|---|---|---|---|
| 5 | IS | 71 | 76 | -0.17 | -0.32 | -0.15 (-0.7) | -0.27 | -0.10 (-0.4) |
| 5 | OOS | 34 | 128 | -0.25 | -0.09 | +0.16 (+0.6) | -0.26 | -0.01 (-0.1) |
| 20 | IS | 70 | 76 | -0.44 | -0.70 | -0.25 (-0.8) | -0.58 | -0.14 (-0.3) |
| 20 | OOS | 33 | 128 | -0.22 | -0.68 | -0.45 (-0.9) | +0.34 | +0.56 (+1.6) |
| 60 | IS | 69 | 76 | -0.90 | -1.67 | -0.77 (-1.1) | -1.05 | -0.15 (-0.2) |
| 60 | OOS | 32 | 128 | +2.22 | +0.38 | -1.84 (-1.5) | +3.99 | +1.78 (+2.0) |

**tsmom12_sign** (literature long leg: Q5 high)

| h | period | months/weeks | stocks | universe net | Q1 net | Q1-U (t) | Q5 net | Q5-U (t) |
|---|---|---|---|---|---|---|---|---|
| 5 | IS | 71 | 76 | -0.17 | -0.30 | -0.14 (-0.6) | -0.26 | -0.10 (-0.3) |
| 5 | OOS | 34 | 128 | -0.25 | -0.10 | +0.15 (+0.6) | -0.35 | -0.10 (-0.6) |
| 20 | IS | 70 | 76 | -0.44 | -0.69 | -0.24 (-0.8) | -0.52 | -0.08 (-0.2) |
| 20 | OOS | 33 | 128 | -0.22 | -0.93 | -0.71 (-1.4) | +0.52 | +0.74 (+2.0) |
| 60 | IS | 69 | 76 | -0.90 | -1.78 | -0.88 (-1.4) | -1.00 | -0.10 (-0.1) |
| 60 | OOS | 32 | 128 | +2.22 | +0.21 | -2.01 (-1.9) | +4.09 | +1.87 (+2.3) |

**vshock5** (literature long leg: Q5 high)

| h | period | months/weeks | stocks | universe net | Q1 net | Q1-U (t) | Q5 net | Q5-U (t) |
|---|---|---|---|---|---|---|---|---|
| 5 | IS | 71 | 77 | -0.19 | -1.02 | -0.83 (-2.7) | +0.18 | +0.36 (+1.2) |
| 5 | OOS | 34 | 128 | -0.22 | -0.49 | -0.27 (-1.0) | +0.16 | +0.39 (+1.5) |
| 20 | IS | 70 | 77 | -0.46 | -1.33 | -0.87 (-1.5) | -0.88 | -0.42 (-1.1) |
| 20 | OOS | 33 | 128 | -0.21 | -0.29 | -0.08 (-0.1) | +0.55 | +0.76 (+1.0) |
| 60 | IS | 69 | 77 | -0.97 | -1.86 | -0.89 (-0.7) | -1.96 | -0.98 (-1.5) |
| 60 | OOS | 32 | 128 | +2.23 | +3.16 | +0.93 (+0.7) | +0.80 | -1.43 (-2.0) |

**vshock5_weekly** (literature long leg: Q5 high)

| h | period | months/weeks | stocks | universe net | Q1 net | Q1-U (t) | Q5 net | Q5-U (t) |
|---|---|---|---|---|---|---|---|---|
| 5 | IS | 291 | 77 | -0.72 | -1.11 | -0.40 (-3.5) | -0.52 | +0.20 (+1.8) |
| 5 | OOS | 137 | 128 | -0.79 | -0.81 | -0.03 (-0.2) | -0.62 | +0.16 (+1.1) |
| 20 | IS | 288 | 77 | -0.76 | -1.73 | -0.97 (-2.8) | -0.53 | +0.23 (+1.0) |
| 20 | OOS | 134 | 128 | -0.50 | -0.79 | -0.29 (-0.6) | +0.35 | +0.86 (+1.8) |
| 60 | IS | 280 | 77 | -1.01 | -1.95 | -0.94 (-1.0) | -1.10 | -0.09 (-0.2) |
| 60 | OOS | 126 | 127 | +1.93 | +2.73 | +0.79 (+0.8) | +2.21 | +0.28 (+0.4) |

**vshock1_weekly** (literature long leg: Q5 high)

| h | period | months/weeks | stocks | universe net | Q1 net | Q1-U (t) | Q5 net | Q5-U (t) |
|---|---|---|---|---|---|---|---|---|
| 5 | IS | 291 | 77 | -0.72 | -1.10 | -0.38 (-3.2) | -0.39 | +0.33 (+1.9) |
| 5 | OOS | 137 | 128 | -0.79 | -1.06 | -0.27 (-2.4) | -0.48 | +0.31 (+1.9) |
| 20 | IS | 288 | 77 | -0.76 | -1.85 | -1.10 (-3.4) | -0.17 | +0.58 (+2.1) |
| 20 | OOS | 134 | 128 | -0.50 | -0.85 | -0.34 (-0.9) | +0.31 | +0.81 (+1.9) |
| 60 | IS | 280 | 77 | -1.01 | -2.63 | -1.62 (-2.2) | -0.70 | +0.31 (+0.6) |
| 60 | OOS | 126 | 127 | +1.93 | +2.84 | +0.91 (+1.0) | +2.32 | +0.39 (+0.7) |

Rows **tsmom12_1_sign** and **tsmom12_sign** split on the sign: the "Q1" column holds stocks with a 12-month return ≤ 0 and
"Q5" those above 0. **mom12_1_xs** is cross-sectional momentum for reference ([[Cross-Sectional Momentum]]).

**Per anomaly:**
1. **Short-term reversal:** fails, and points the other way. No horizon shows losers beating the universe in either
   period. Weekly losers lag (20 sessions: IS -0.57%, t -2.1; OOS -0.49%, t -1.4).
2. **MAX:** IS agrees with Bali et al.: high MAX lags by -0.83% over 20 sessions (t -2.0). OOS flips to +1.20% (t 1.3).
   Fails OOS.
   - **Auto-rejection cap:** ARA is 35% (≤ Rp 200), 25% (Rp 200-5,000) and 20% (> Rp 5,000), sources Ajaib and Bareksa
     below. In the liquid set the median monthly MAX is 5.4% (80th percentile 9.2%, 95th 17.7%, 99th 25.0%). Only 2.1%
     of liquid stock-months have a day within 1.5 pp of the ARA limit, and 9.5% of the top-MAX quintile. ARA therefore
     caps MAX rarely among liquid stocks; it binds in the thin stocks excluded here.
   - **ARB:** it does not touch MAX, but it truncates the downside. The pandemic-era asymmetric 7% ARB lasted until
     symmetric limits returned on 4 September 2023 (Bareksa); a 15% ARB applies from 8 April 2025 (CNBC Indonesia).
     Reports for late 2026 conflict and were not resolved. Six liquid stock-days rose more than the band allows:
     adjustment, IPO or corporate-action artefacts.
3. **IVOL:** IS high IVOL lags at 60 sessions (-2.18%, t -1.8). OOS flips (+1.57%, t 0.6). Fails.
4. **Amihud:** no illiquidity premium inside the liquid set (IS Q5-U 20 sessions -0.28%, t -0.4). OOS the most liquid
   quintile lags (-2.09% at 60 sessions, t -3.1), but IS does not show it. Fails.
5. **52-week high:** IS near-high quintile +2.75% at 60 sessions (t 2.1). OOS +0.12% (t 0.1). Fails OOS. The
   52-Week High strategies already enter at the high, which is a different (event) signal.
6. **Time-series momentum:**
   - *Per stock:* positive 12-month return stocks show nothing IS (-0.08% at 20 sessions, t -0.2) and a gain OOS
     (+0.74%, t 2.0). Fails IS as a cross-sectional rule. It works as a trade filter (below).
   - *IHSG, monthly, long IHSG or cash:* fails both periods.

| IHSG TSMOM | months on/off | IHSG next month, on / off | liquid EW next month, on / off | timed total vs buy-hold (0.6% per switch) |
|---|---|---|---|---|
| 12-0 IS | 43 / 29 | -0.37% / +1.05% | -0.35% / +1.15% | -22.3% vs +9.1% |
| 12-0 OOS | 22 / 12 | -1.02% / -0.27% | +0.57% / -0.15% | -25.1% vs -27.9% |
| 12-1 IS | 43 / 29 | -0.01% / +0.51% | +0.23% / +0.28% | -7.1% vs +9.1% |
| 12-1 OOS | 20 / 14 | -0.93% / -0.51% | +0.42% / +0.16% | -22.2% vs -27.9% |

8. **High-volume premium:** holds as a relative effect, see the Verdict. The one-day shock works better than the 5-day
   average. The high-volume quintile's own net return is still -0.39% (IS) / -0.48% (OOS) at 5 sessions, so it is a
   ranking aid, not a trade.
9. **Turn of the month and weekday:** fails.

| Calendar | TOM mean %/day | other days | diff (t) | weekday means Mon..Fri (%/day) |
|---|---|---|---|---|
| IHSG IS | +0.038 | +0.009 | +0.03 (0.4) | -0.112 (t -1.9 vs all-day mean), +0.056, +0.006, +0.040, +0.085 |
| IHSG OOS | -0.103 | -0.023 | -0.08 (-0.6) | -0.083 (t -0.4), +0.045, +0.087, -0.045, -0.209 |
| Liquid EW IS | +0.083 | +0.004 | +0.08 (0.9) | -0.043, +0.099, -0.038, +0.033, +0.050 |
| Liquid EW OOS | -0.044 | +0.026 | -0.07 (-0.4) | +0.015, +0.205, +0.046, +0.029, -0.249 (t -1.7) |

   - **TOM as a trade** (buy the open of the last session, sell the close of day +3, liquid stocks, net): IS -0.54%
     (72 months), OOS -0.99% (34). Any 4-session window nets about -0.75%, so the cost alone eats it.
   - **Monday:** IS -0.11% on IHSG (t -1.9). OOS it is not there.

## (b) Anomalies as a confluence on the trend strategies' trades
**Rule fixed on in-sample only, before any OOS trade was read** (`conf_is.py` → `is_rules.json`, then `conf_oos.py`
once):
- Tercile edges come from the pooled IS trades of the five strategies.
- A feature becomes a candidate when its worst tercile is an end tercile, dropping it raises pooled IS expectancy by at
  least 0.05 R, and dropping it raises IS expectancy in at least 4 of 5 strategies.
- Seven features passed: rev5, max21, ivol60, amihud60, mom12_1, mom12 (all "keep above the low tercile edge"), and none
  of the others.

| feature | IS tercile edges | IS exp R T1/T2/T3 | OOS exp R T1/T2/T3 (n) | IS rule |
|---|---|---|---|---|
| rev5 | 4.94 / 11.8 | +0.22 / +0.40 / +0.62 | +0.09 / +0.43 / +0.52 (466/456/840) | keep > 4.94 |
| rev21 | 7.39 / 17.4 | +0.43 / +0.20 / +0.61 | +0.28 / +0.18 / +0.58 (540/463/759) | none |
| max21 | 5.47 / 9.48 | +0.23 / +0.45 / +0.58 | +0.18 / +0.43 / +0.46 (465/449/848) | keep > 5.47 |
| ivol60 | 2.22 / 3.41 | +0.21 / +0.48 / +0.54 | +0.46 / +0.34 / +0.36 (492/414/856) | keep > 2.22 |
| amihud60 | 0.11 / 0.759 | +0.13 / +0.61 / +0.49 | +0.30 / +0.13 / +0.61 (483/520/747) | keep > 0.11 |
| h52 | 0.987 / 1 | +0.39 / +0.47 | +0.21 / +0.45 (521/1241) | none |
| mom12_1 | 13.1 / 70 | +0.24 / +0.33 / +0.68 | +0.34 / +0.16 / +0.62 (557/577/628) | keep > 13.1 |
| mom12 | 26.9 / 93 | +0.16 / +0.45 / +0.64 | +0.01 / +0.37 / +0.65 (470/603/689) | keep > 26.9 |
| vshock | 1.37 / 3.07 | +0.36 / +0.30 / +0.62 | +0.45 / +0.14 / +0.48 (478/464/820) | none |
| vshock5 | 0.982 / 1.73 | +0.41 / +0.49 / +0.37 | +0.44 / +0.28 / +0.41 (518/491/753) | none |
| vrank50 | 81.6 / 98 | +0.43 / +0.49 / +0.30 | +0.32 / +0.25 / +0.49 (490/460/812) | none |
| ih_mom12 | 2.05 / 11.4 | +0.46 / +0.28 / +0.48 | +0.21 / +0.88 / -0.09 (358/737/674) | none |
| ih_mom12_1 | -0.204 / 10.4 | +0.47 / +0.24 / +0.52 | +0.48 / +0.71 / -0.13 (408/764/597) | none |


**Rule rev5 > 4.94**

| strategy | IS n all/kept | IS exp all/kept | IS demo all/kept | OOS n all/kept | OOS exp all/kept | OOS demo all/kept (DD) | tie-shuffled OOS demo median all/kept |
|---|---|---|---|---|---|---|---|
| 52w-high-hold-alt-v3 | 388/317 | +0.59/+0.62 | +121%/+104% | 242/197 | +0.63/+0.87 | +46% (-15.2)/+80% (-11.6) | +43%/+82% |
| 52w-high-hold-v4 | 671/541 | +0.35/+0.38 | +43%/+63% | 423/343 | +0.41/+0.55 | +122% (-10.5)/+151% (-8.0) | +108%/+163% |
| 52w-high-hold-v6 | 582/455 | +0.33/+0.36 | +69%/+86% | 354/275 | +0.49/+0.68 | +98% (-10.7)/+102% (-8.1) | +82%/+105% |
| calm-uptrend-v2 | 645/111 | +0.38/+1.37 | +104%/+155% | 291/53 | +0.17/+0.00 | +39% (-8.6)/-6% (-10.5) | +46%/-6% |
| elliott-wave3-swing-v8 | 334/307 | +0.51/+0.54 | +65%/+56% | 459/428 | +0.26/+0.20 | +34% (-5.5)/+29% (-5.8) | +25%/+27% |

**Rule max21 > 5.47**

| strategy | IS n all/kept | IS exp all/kept | IS demo all/kept | OOS n all/kept | OOS exp all/kept | OOS demo all/kept (DD) | tie-shuffled OOS demo median all/kept |
|---|---|---|---|---|---|---|---|
| 52w-high-hold-alt-v3 | 388/267 | +0.59/+0.78 | +121%/+223% | 242/171 | +0.63/+0.95 | +46% (-15.2)/+82% (-10.6) | +43%/+88% |
| 52w-high-hold-v4 | 671/460 | +0.35/+0.46 | +43%/+135% | 423/311 | +0.41/+0.54 | +122% (-10.5)/+87% (-16.0) | +108%/+102% |
| 52w-high-hold-v6 | 582/372 | +0.33/+0.45 | +69%/+175% | 354/243 | +0.49/+0.68 | +98% (-10.7)/+101% (-10.8) | +82%/+104% |
| calm-uptrend-v2 | 645/333 | +0.38/+0.43 | +104%/+45% | 291/152 | +0.17/+0.03 | +39% (-8.6)/+11% (-13.6) | +46%/+8% |
| elliott-wave3-swing-v8 | 334/284 | +0.51/+0.54 | +65%/+83% | 459/420 | +0.26/+0.21 | +34% (-5.5)/+44% (-4.3) | +25%/+35% |

**Rule ivol60 > 2.22**

| strategy | IS n all/kept | IS exp all/kept | IS demo all/kept | OOS n all/kept | OOS exp all/kept | OOS demo all/kept (DD) | tie-shuffled OOS demo median all/kept |
|---|---|---|---|---|---|---|---|
| 52w-high-hold-alt-v3 | 388/234 | +0.59/+0.80 | +121%/+190% | 242/150 | +0.63/+0.84 | +46% (-15.2)/+62% (-10.7) | +43%/ |
| 52w-high-hold-v4 | 671/423 | +0.35/+0.49 | +43%/+110% | 423/284 | +0.41/+0.39 | +122% (-10.5)/+79% (-12.4) | +108%/ |
| 52w-high-hold-v6 | 582/334 | +0.33/+0.49 | +69%/+139% | 354/215 | +0.49/+0.51 | +98% (-10.7)/+78% (-11.5) | +82%/ |
| calm-uptrend-v2 | 645/455 | +0.38/+0.38 | +104%/+77% | 291/204 | +0.17/+0.05 | +39% (-8.6)/+31% (-6.6) | +46%/ |
| elliott-wave3-swing-v8 | 334/289 | +0.51/+0.54 | +65%/+86% | 459/417 | +0.26/+0.23 | +34% (-5.5)/+43% (-4.8) | +25%/ |

**Rule amihud60 > 0.11**

| strategy | IS n all/kept | IS exp all/kept | IS demo all/kept | OOS n all/kept | OOS exp all/kept | OOS demo all/kept (DD) | tie-shuffled OOS demo median all/kept |
|---|---|---|---|---|---|---|---|
| 52w-high-hold-alt-v3 | 388/249 | +0.59/+0.79 | +121%/+98% | 242/167 | +0.63/+0.69 | +46% (-15.2)/+42% (-13.3) | +43%/ |
| 52w-high-hold-v4 | 671/446 | +0.35/+0.51 | +43%/+85% | 423/301 | +0.41/+0.43 | +122% (-10.5)/+56% (-13.6) | +108%/ |
| 52w-high-hold-v6 | 582/361 | +0.33/+0.50 | +69%/+128% | 354/237 | +0.49/+0.57 | +98% (-10.7)/+86% (-12.6) | +82%/ |
| calm-uptrend-v2 | 645/402 | +0.38/+0.55 | +104%/+87% | 291/195 | +0.17/+0.20 | +39% (-8.6)/+41% (-6.4) | +46%/ |
| elliott-wave3-swing-v8 | 334/273 | +0.51/+0.49 | +65%/+26% | 459/366 | +0.26/+0.29 | +34% (-5.5)/+19% (-5.4) | +25%/ |

**Rule mom12_1 > 13.1**

| strategy | IS n all/kept | IS exp all/kept | IS demo all/kept | OOS n all/kept | OOS exp all/kept | OOS demo all/kept (DD) | tie-shuffled OOS demo median all/kept |
|---|---|---|---|---|---|---|---|
| 52w-high-hold-alt-v3 | 388/241 | +0.59/+0.84 | +121%/+196% | 242/156 | +0.63/+0.67 | +46% (-15.2)/+46% (-10.3) | +43%/ |
| 52w-high-hold-v4 | 671/418 | +0.35/+0.43 | +43%/+123% | 423/274 | +0.41/+0.41 | +122% (-10.5)/+87% (-11.4) | +108%/ |
| 52w-high-hold-v6 | 582/350 | +0.33/+0.49 | +69%/+145% | 354/218 | +0.49/+0.47 | +98% (-10.7)/+114% (-8.4) | +82%/ |
| calm-uptrend-v2 | 645/519 | +0.38/+0.38 | +104%/+115% | 291/232 | +0.17/+0.30 | +39% (-8.6)/+67% (-6.3) | +46%/ |
| elliott-wave3-swing-v8 | 334/190 | +0.51/+0.60 | +65%/+76% | 459/325 | +0.26/+0.29 | +34% (-5.5)/-4% (-11.2) | +25%/ |

**Rule mom12 > 26.9**

| strategy | IS n all/kept | IS exp all/kept | IS demo all/kept | OOS n all/kept | OOS exp all/kept | OOS demo all/kept (DD) | tie-shuffled OOS demo median all/kept |
|---|---|---|---|---|---|---|---|
| 52w-high-hold-alt-v3 | 388/246 | +0.59/+0.96 | +121%/+299% | 242/171 | +0.63/+0.82 | +46% (-15.2)/+46% (-12.3) | +43%/+44% |
| 52w-high-hold-v4 | 671/429 | +0.35/+0.49 | +43%/+191% | 423/304 | +0.41/+0.57 | +122% (-10.5)/+152% (-9.9) | +108%/+148% |
| 52w-high-hold-v6 | 582/353 | +0.33/+0.51 | +69%/+161% | 354/243 | +0.49/+0.70 | +98% (-10.7)/+142% (-8.3) | +82%/+145% |
| calm-uptrend-v2 | 645/486 | +0.38/+0.41 | +104%/+115% | 291/211 | +0.17/+0.33 | +39% (-8.6)/+56% (-6.5) | +46%/+57% |
| elliott-wave3-swing-v8 | 334/206 | +0.51/+0.54 | +65%/+59% | 459/363 | +0.26/+0.32 | +34% (-5.5)/+16% (-6.4) | +25%/+9% |

**Tie-order noise:** D-079 notes the demo account moves 20-30% on the order of same-bar entries alone. The last column
re-runs the OOS demo with same-bar entries shuffled (50 seeds, median). The mom12 gains for v4 (+108% → +148%; 10th-90th
percentile 61-131% → 117-164%) and v6 (+82% → +145%; 67-96% → 137-152%) are larger than that noise. Calm v2 (+46% →
+57%) and Alt v3 (+43% → +44%) are within it.

**Reading:**
- **mom12 > 26.9 is the confluence candidate.** OOS expectancy rose in all five strategies (+0.63 → +0.82R,
  +0.41 → +0.57R, +0.49 → +0.70R, +0.17 → +0.33R, +0.26 → +0.32R) and the demo drawdown fell in four.
  - **Gain-first rule:** it raises the demo return for v4, v6 and Calm v2, is flat for Alt v3, and lowers it for
    Elliott Wave 3 v8 (+34% → +16%; tie median +25% → +9%). Apply it to v4, v6 and Calm v2 only.
  - **Caution:** choosing which strategies get the rule used the OOS figures. The IS demo already pointed the same
    way for Elliott v8 (+65% → +59%), and it favoured Alt v3 (+121% → +299%), which stayed flat OOS. The choice needs a
    forward test or a fresh period before it is trusted.
  - **Overlap:** Calm v2 and Elliott v8 already score `roc(close, 120) > 30`. The 52-Week family has no 12-month return
    check: a base under a 250-session high can have a small yearly gain.
- **rev5 > 4.94 (a strong last week, continuation):** OOS it helps all three 52-Week strategies:
  - Alt v3: expectancy +0.63 → +0.87R, demo +46% → +80%
  - v4: +0.41 → +0.55R, +122% → +151%
  - v6: +0.49 → +0.68R, +98% → +102%

  It fails Calm v2 and Elliott v8. Calm entries are calm by design: only 111 of 645 IS trades pass, and OOS kept 53 with
  a -6% demo. The pooled tercile cut does not suit Calm.
- **max21 > 5.47 and ivol60 > 2.22:** mixed OOS (v4 demo +122% → +87% under max21; ivol lowers v4, Calm and Elliott
  expectancy). Not adopted. Their IS direction is the reverse of the cross-sectional papers: on IDX, trend entries in
  "lottery-like" stocks did better in sample.
- **amihud60 > 0.11:** OOS expectancy up slightly in all five, but the demo return fell in four (v4 +122% → +56%).
  Fails the gain-first rule. Thin stocks also fill worse than a backtest fill.
- **mom12_1 > 13.1:** OOS change near zero (v4 +0.41 → +0.41R). Dropping the last month loses the effect. On IDX the
  recent month is part of the signal, consistent with the continuation found under reversal.
- **IHSG 12-month trend (ih_mom12):** no IS rule. OOS the top tercile was the worst (-0.09R): IHSG momentum is no
  confluence.

### DSL conditions
| Anomaly | Condition | Status |
|---|---|---|
| 12-month TSMOM per stock | `roc(close, 252) > 26.9` | candidate for 52-Week High Hold v4, v6 and Calm Uptrend v2; forward test first |
| Weekly continuation (reverse reversal) | `roc(close, 5) > 4.94` | candidate for the 52-Week family only; same caution |
| MAX (not adopted) | `highest(roc(close, 1), 21) > 5.47` | expressible today |
| Amihud (not adopted) | `sma(abs(roc(close, 1)) / (close * volume / 1e9), 60) > 0.11` | a zero-volume day divides by 0. A clean version needs a new function `amihud(n)` = mean over the last n sessions with volume > 0 of abs(r) / (close × volume). Not added. |
| IVOL (not adopted) | not expressible | needs `ivol(n)` = std of residuals of the stock's daily returns regressed on IHSG daily returns over n sessions. Not added. |
| IHSG TSMOM (failed) | not expressible | needs an index series function, e.g. `index_roc(n)` on IDX:COMPOSITE. Not added (D-079 also declined `ix_*`). |
| High-volume premium | `volume / prev(sma(volume, 50), 1) > 3.07` (top IS tercile) | failed the IS rule as a trade filter; ranking use only |

## (7) Volatility-managed sizing
Same trade list, same demo account (copy of `demo_account` with a per-trade risk multiplier m; m = 1 reproduces the
saved figure, asserted).
- **Multiplier:** m = clip((target / σ20)^p, 0.25, cap). σ20 is the 20-session realised vol (stock or IHSG) at the
  signal bar; target is the strategy's IS median σ20.
- **Variants:** p = 1 is inverse vol, p = 2 is inverse variance (Moreira-Muir). cap = 1 keeps every trade at or under
  the 1% risk in `config/risk.yaml`. Rows marked * allow up to 2% and **break risk.yaml**: research only.

| strategy | sizing | IS demo | IS DD | IS ret/DD | OOS demo | OOS DD | OOS ret/DD | mean m OOS |
|---|---|---|---|---|---|---|---|---|
| 52w-high-hold-alt-v3 | flat | +120.8% | -18.1 | 6.67 | +46.3% | -15.2 | 3.05 | 1.0 |
| 52w-high-hold-alt-v3 | stock_1/vol_cap1 | +118.3% | -17.0 | 6.96 | +43.2% | -12.8 | 3.38 | 0.8 |
| 52w-high-hold-alt-v3 | stock_1/var_cap1 | +108.2% | -16.5 | 6.56 | +37.4% | -11.7 | 3.2 | 0.71 |
| 52w-high-hold-alt-v3 | ihsg_1/vol_cap1 | +139.6% | -18.4 | 7.59 | +43.3% | -13.4 | 3.23 | 0.82 |
| 52w-high-hold-alt-v3 | ihsg_1/var_cap1 | +130.7% | -16.6 | 7.87 | +44.0% | -11.1 | 3.96 | 0.72 |
| 52w-high-hold-alt-v3 | stock_1/vol_cap2* | +88.5% | -18.7 | 4.73 | +38.1% | -14.8 | 2.57 | 1.06 |
| 52w-high-hold-alt-v3 | ihsg_1/vol_cap2* | +145.5% | -19.4 | 7.5 | +41.7% | -13.1 | 3.18 | 0.87 |
| 52w-high-hold-v4 | flat | +43.1% | -15.2 | 2.84 | +122.2% | -10.5 | 11.64 | 1.0 |
| 52w-high-hold-v4 | stock_1/vol_cap1 | +46.0% | -13.4 | 3.43 | +102.9% | -8.5 | 12.11 | 0.77 |
| 52w-high-hold-v4 | stock_1/var_cap1 | +48.7% | -13.7 | 3.55 | +99.4% | -7.4 | 13.43 | 0.67 |
| 52w-high-hold-v4 | ihsg_1/vol_cap1 | +59.5% | -14.8 | 4.02 | +75.8% | -9.7 | 7.81 | 0.8 |
| 52w-high-hold-v4 | ihsg_1/var_cap1 | +69.9% | -16.9 | 4.14 | +52.6% | -8.6 | 6.12 | 0.7 |
| 52w-high-hold-v4 | stock_1/vol_cap2* | +45.7% | -17.5 | 2.61 | +123.9% | -7.4 | 16.74 | 1.01 |
| 52w-high-hold-v4 | ihsg_1/vol_cap2* | +38.6% | -21.9 | 1.76 | +77.2% | -10.0 | 7.72 | 0.86 |
| 52w-high-hold-v6 | flat | +68.8% | -10.0 | 6.88 | +98.2% | -10.7 | 9.18 | 1.0 |
| 52w-high-hold-v6 | stock_1/vol_cap1 | +60.1% | -13.3 | 4.52 | +90.2% | -8.3 | 10.87 | 0.8 |
| 52w-high-hold-v6 | stock_1/var_cap1 | +61.9% | -14.7 | 4.21 | +88.4% | -7.0 | 12.63 | 0.71 |
| 52w-high-hold-v6 | ihsg_1/vol_cap1 | +70.5% | -14.8 | 4.76 | +68.6% | -9.1 | 7.54 | 0.81 |
| 52w-high-hold-v6 | ihsg_1/var_cap1 | +68.1% | -16.0 | 4.26 | +55.3% | -8.2 | 6.74 | 0.71 |
| 52w-high-hold-v6 | stock_1/vol_cap2* | +43.5% | -11.8 | 3.69 | +101.0% | -7.6 | 13.29 | 1.06 |
| 52w-high-hold-v6 | ihsg_1/vol_cap2* | +60.4% | -14.0 | 4.31 | +69.6% | -9.4 | 7.4 | 0.86 |
| calm-uptrend-v2 | flat | +103.8% | -15.5 | 6.7 | +39.0% | -8.6 | 4.53 | 1.0 |
| calm-uptrend-v2 | stock_1/vol_cap1 | +88.1% | -15.4 | 5.72 | +41.6% | -8.1 | 5.14 | 0.85 |
| calm-uptrend-v2 | stock_1/var_cap1 | +83.6% | -15.3 | 5.46 | +51.6% | -6.7 | 7.7 | 0.76 |
| calm-uptrend-v2 | ihsg_1/vol_cap1 | +83.0% | -15.5 | 5.35 | +47.5% | -7.0 | 6.79 | 0.83 |
| calm-uptrend-v2 | ihsg_1/var_cap1 | +76.0% | -15.3 | 4.97 | +52.2% | -6.8 | 7.68 | 0.73 |
| calm-uptrend-v2 | stock_1/vol_cap2* | +89.4% | -16.3 | 5.48 | +44.0% | -8.6 | 5.12 | 1.04 |
| calm-uptrend-v2 | ihsg_1/vol_cap2* | +91.8% | -15.7 | 5.85 | +46.8% | -7.4 | 6.32 | 0.9 |
| elliott-wave3-swing-v8 | flat | +65.0% | -9.1 | 7.14 | +34.4% | -5.5 | 6.25 | 1.0 |
| elliott-wave3-swing-v8 | stock_1/vol_cap1 | +62.8% | -10.8 | 5.81 | +27.6% | -5.3 | 5.21 | 0.78 |
| elliott-wave3-swing-v8 | stock_1/var_cap1 | +62.9% | -9.9 | 6.35 | +22.5% | -5.3 | 4.25 | 0.66 |
| elliott-wave3-swing-v8 | ihsg_1/vol_cap1 | +67.0% | -9.7 | 6.91 | +11.1% | -5.4 | 2.06 | 0.93 |
| elliott-wave3-swing-v8 | ihsg_1/var_cap1 | +56.5% | -10.4 | 5.43 | +9.9% | -5.6 | 1.77 | 0.87 |
| elliott-wave3-swing-v8 | stock_1/vol_cap2* | +72.3% | -12.3 | 5.88 | +29.0% | -6.9 | 4.2 | 0.93 |
| elliott-wave3-swing-v8 | ihsg_1/vol_cap2* | +60.2% | -10.2 | 5.9 | +14.4% | -6.3 | 2.29 | 1.08 |

**Reading:**
- **Under the 1% ceiling the scaling only shrinks trades.** It cut the OOS demo return in 4 of 5 strategies, for 1-3 pp
  less drawdown. OOS return per unit of drawdown improved for 52-Week v4/v6 with stock vol (IS it fell for v6), but
  the rule ranks total gain first.
- **IHSG vol** hurt the 52-Week family most (v4 OOS +122% → +76%): the big IDX winners start in volatile markets.
- **Calm Uptrend v2** is the one gain (+39% → +52%, drawdown -8.6% → -6.7%, inverse variance on stock vol). IS it went
  the other way (+104% → +84%), so it does not pass IS.
- **Uncapped scaling** gives nothing either (v4 +124% vs +122%).
- **Why it adds so little:** the trade R is already normalised by a 3-4 ATR stop, so most of the vol-scaling is done
  before m. Verdict: no change.

## (10) Deflated Sharpe Ratio
- **Trials counted:**
  - 67 finished IDX daily batch jobs in `data/results/batch/` (26 distinct spec names, among them deleted versions).
    54 of them have ≥ 10 OOS trades; their OOS Sharpe ratios give V[SR].
  - Also 46 hourly IDX batches; D-079's 21 OOS looks in round 3 "on top of the earlier ones"; about 30 hourly conditions
    screened; the 2026-11-26 event study (14 signals × 5 filter columns); and this note's 37 looks.
- **Count used and its uncertainty:**
  - Floor: 26 distinct daily specs.
  - Likely: 67 daily jobs. Re-runs of an unchanged spec inflate this; research screens never run as batches deflate it.
  - Shown up to 300.
- **Return units:**
  - Per trade (R, T = OOS trades): overlapping trades are not independent, so this DSR is too generous.
  - Per month (pooled 1%-risk account, T = 28-33 OOS months).

| Strategy | OOS trades | SR/trade | skew | kurt | months | SR/month (ann.) | PSR (N=1) | DSR N=26 | DSR N=67 | DSR N=150 | DSR N=300 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 52-Week High Hold v4 | 423 | 0.126 | 4.77 | 35.2 | 33 | 0.313 (1.08) | 1.00 / 0.997 | 0.004 / 0.143 | 0.000 / 0.038 | 0.000 / 0.010 | 0.000 / 0.003 |
| 52-Week High Hold v6 | 354 | 0.142 | 4.71 | 33.4 | 33 | 0.333 (1.15) | 1.00 / 0.999 | 0.019 / 0.168 | 0.001 / 0.042 | 0.000 / 0.011 | 0.000 / 0.003 |
| 52-Week High Hold Alt v3 | 242 | 0.174 | 3.34 | 16.4 | 33 | 0.305 (1.06) | 1.00 / 0.998 | 0.164 / 0.109 | 0.033 / 0.023 | 0.006 / 0.005 | 0.001 / 0.001 |
| Calm Uptrend v2 | 291 | 0.070 | 8.83 | 107.8 | 32 | 0.206 (0.71) | 0.952 / 0.922 | 0.000 / 0.059 | 0.000 / 0.017 | 0.000 / 0.006 | 0.000 / 0.002 |
| Elliott Wave 3 v8 | 459 | 0.077 | 6.39 | 54.4 | 28 | 0.237 (0.82) | 0.985 / 0.976 | 0.000 / 0.049 | 0.000 / 0.010 | 0.000 / 0.002 | 0.000 / 0.001 |

Cells are per-trade / per-month DSR. Benchmark Sharpe SR0 at N = 26 / 67 / 150 / 300: per trade 0.22 / 0.26 / 0.29 /
0.32 (V[SR] 0.0119); per month 0.43 / 0.52 / 0.58 / 0.62 (V[SR] 0.0465).

**Reading:**
- **Without deflation** every strategy's OOS Sharpe is above zero with ≥ 92% probability (PSR).
- **With 26 or more trials** none is above the best-of-N benchmark with any confidence. The best is Alt v3, per trade
  0.16 at N = 26.
- **V[SR] is wide** because the trials include failed designs (OOS SR per trade from -0.30 to +0.23). A narrower V[SR]
  (only the 52-Week family) would lower SR0 and raise the DSR. Not computed.
- **Bottom line:** the trend family's OOS record is still consistent with selection luck. That is the strongest reason
  to forward-test before trusting any grade.

## OOS looks spent in this note
Every design was fixed before its script first ran, and each script ran once. Exceptions: `volsize.py` was re-run
after a refactor with identical output, and `tie.py` re-read the three frozen rules under shuffled tie order, with no
rule re-chosen.
- **(a):** 13 sorts × 3 horizons, one run: 13 looks.
- **(b):** 13 features, one run: 13 looks, 7 of them candidate rules.
- **(7):** 7 sizing variants, IS and OOS in one run: 7 looks.
- **(9) and (6):** turn of the month, weekday, IHSG TSMOM 12-0 and 12-1: 4 looks.

**Total: 37 looks.** With 37 looks, about 2 nominal t > 2 results are expected by chance. The high-volume premium
(t 1.9 OOS) and the mom12 filter must be read with that in mind.

## Not tested
- **Factor model:** FF3 or size/value controls. There are no IDX factor files here; IVOL is a CAPM residual against
  IHSG.
- **Universe:** delisted stocks (survivorship); LQ45-only runs.
- **Costs:** tick size; a worse fill in thin stocks for the Amihud rule.
- **Sorts:** double sorts (e.g. MAX within IVOL); per-strategy tercile cuts (the pooled cut misfits Calm Uptrend).
- **Weekday:** open-to-close or overnight returns.
- **Other strategies:** the hourly strategies, Foreign Accumulation, Elliott ABC and Harmonic trades.
- **High-volume premium:** the paper's exact formation design (not confirmed from the full text).
- **Validation:** a forward test of `roc(close, 252) > 26.9` and `roc(close, 5) > 4.94`.

## Files
Scripts and results in the session scratchpad `quantlab2/`: `features.py`, `xsec.py`, `trades.py`, `conf_is.py`,
`conf_oos.py`, `volsize.py` + `acct.py`, `tie.py`, `misc.py`, `dsr.py`, `tables.py` and their JSON. The scratchpad is
temporary.

## Related
[[Market Breadth]] (the stronger market filter, 2026-11-26) · [[Cross-Sectional Momentum]] · [[Low-Beta Anomaly]] (also no
edge on IDX) · [[2026-11-26 Why known setups fail on IDX]] · [[Decision Log]] D-079.

## Sources
- Bali, Cakici, Whitelaw (2011): https://econpapers.repec.org/RePEc:eee:jfinec:v:99:y:2011:i:2:p:427-446
- George, Hwang (2004): https://www.bauer.uh.edu/tgeorge/papers/gh5-paper.pdf
- Gervais, Kaniel, Mingelgrin (2001): https://econpapers.repec.org/RePEc:bla:jfinan:v:56:y:2001:i:3:p:877-919
- Moreira, Muir (2017): https://www.nber.org/papers/w22208
- Ang, Hodrick, Xing, Zhang (2006): https://econpapers.repec.org/RePEc:bla:jfinan:v:61:y:2006:i:1:p:259-299
- Bailey, López de Prado (2014): https://papers.ssrn.com/abstract=2460551
- ARA bands: https://ajaib.co.id/belajar/berita/aturan-baru-ara-arb-saham-28-september-2026 and
  https://www.bareksa.com/berita/saham/2023-08-31/bei-aturan-baru-batasan-persentase-auto-rejection-simetris-berlaku-mulai-4-september-2023/amp
- ARB 15% from 8 April 2025: https://www.cnbcindonesia.com/market/20250408084106-17-624101/bei-ubah-kebijakan-arb-ini-aturan-terbarunya
