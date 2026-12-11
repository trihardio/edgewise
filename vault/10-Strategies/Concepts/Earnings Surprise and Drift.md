---
type: concept
status: draft
family: Quant
aliases: ['PEAD', 'Post-earnings announcement drift', 'Earnings surprise', 'SUE', 'Earnings gap']
detector: scripts/learn_fundamentals.py (run_earnings); no DSL function yet
tags: [concept, quant, fundamentals, earnings, nasdaq]
source: claude
updated: 2026-12-10
---
# Earnings Surprise and Drift
## Definition
An earnings surprise is reported earnings per share against what analysts expected. Post-earnings announcement drift
(PEAD) is the claim that prices keep moving in the direction of the surprise for weeks or months, because investors
update slowly. It is one of the oldest anomalies in the literature, and the one most often said to have faded.
## Objective detection rule
Data: Yahoo through `yfinance` `Ticker.get_earnings_dates(limit=100)`: columns `EPS Estimate`, `Reported EPS`,
`Surprise(%)`, indexed by announcement time (New York). Price: Yahoo daily bars, split adjusted, not dividend adjusted.
- Surprise sign: `Surprise(%) > 0` is positive, `< 0` negative; zero is dropped.
- Variant A: entry at the open of the first trading day after the announcement DATE (immune to wrong times).
- Variant B: entry at the open after the reaction day. Reaction day = the announcement day if the time is before 16:00,
  else the next trading day. So B enters one day later than A for after-close reports.
- Variant C (the gap fallback when no surprise field exists): sign of the reaction day's close-to-close return, entry
  as in B. Known at the reaction close, entered at the next open: no lookahead.
- Variant D: top against bottom third of surprise %, cut from IS events only (2.63% and 9.21%).
- Exit: the open 5, 20 or 60 trading days after entry. Abnormal return = stock return minus QQQ over the same open dates.
## Parameters
| Name | Default | Notes |
|---|---|---|
| Horizons | 5, 20, 60 trading days | Decided before looking |
| Tercile cuts | IS only | D variant |
| Cost | 4 bps round trip | US: fees 0, slippage 2 bps a side (`config/markets.yaml`) |
| Cluster | calendar quarter | Bootstrap resamples whole quarters because events share one market |
## Variants and where schools disagree
Analyst-estimate surprise (this note) against SUE (standardized unexpected earnings from a seasonal random walk, used
by Bernard and Thomas) against the announcement-day return (also called earnings gap, Variant C). Large caps against
microcaps. Whether the drift is gone (Martineau) or alive (secondary source below).
## Pitfalls
- Yahoo announcement times are approximate. In this sample 2,164 of 2,476 events are stamped 16:00 or later, 516 before
  09:30 (some stamped 16:00 may really be earlier), 28 inside the session and 1 at 00:00. Variant A avoids relying on them.
- Yahoo `Surprise(%)` is close to but not exactly (reported - estimate) / estimate. AAPL 2026-11-02 shows 1.98, 2.10,
  5.80%; the formula gives 6.06%. Likely rounded inputs.
- 84.8% of surprises are positive. Companies guide analysts down and then beat. A "beat" is the norm, so the sign carries
  little information and the negative group is small (292 IS, 85 OOS).
- The reaction day's return agrees with the surprise sign only 57% of the time. The market reacts to guidance and
  quality of the beat, not only EPS.
- Survivorship: the 30 names are today's large Nasdaq companies. Their unconditional 60-day mean was +4.05% IS, above any
  fair baseline. The test compares groups inside that universe, so the bias mostly cancels, but it does not vanish.
- Overlap: 60-day windows for one stock never overlap (reports are about 63 days apart) but different stocks share the
  same market, hence the quarter clusters.
- 55 cells in the whole script (31 macro, 24 here). One or two "significant" cells are expected from chance alone.
## Evidence
- Bernard and Thomas (1989), "Post-Earnings-Announcement Drift: Delayed Price Response or Risk Premium?", Journal of
  Accounting Research 27 (Supplement): 1-36. Citation and the question (delayed price response against risk) confirmed
  on RePEc. The magnitude figures are from secondary sources (a 2020 working paper reports about 2% over 60 trading days
  for the top and bottom groups; Wikipedia reports the top-minus-bottom decile spread was positive in 41 of 48 quarters
  from 1974 to 1985): (unverified against the paper).
- Martineau (2022), "Rest in Peace Post-Earnings Announcement Drift", Critical Finance Review 11(3-4): 613-646. Prices now
  largely absorb the surprise on the announcement date; for large stocks PEAD has been non-existent since 2006 and it has
  only recently disappeared for microcaps. Checked against the RePEc and publisher listings.
- A UCLA Anderson research brief says two papers accepted in 2025 contradict Martineau and find PEAD alive. I did not
  read them (secondary, unverified).
- Sloan (1996), The Accounting Review 71(3): 289-315, finds the market fixates on headline earnings; the abnormal returns of
  high and low accrual firms concentrate around later earnings announcements. See [[Quality and Profitability]].
## Measured on Edgewise data (2026-11-25)
Script: `scripts/learn_fundamentals.py`. 2,476 events, 30 liquid Nasdaq names (AAPL MSFT NVDA AMZN GOOGL META AVGO COST NFLX
AMD ADBE PEP CSCO INTC QCOM TXN AMGN INTU ISRG AMAT BKNG HON SBUX MDLZ GILD ADP LRCX MU CMCSA TMUS), announcements
2005-01-11 to 2026-08-12. IS to 2020-07-13, OOS after. Mean forward return difference, positive group minus negative group,
in percentage points with a 95% cluster-bootstrap interval. n is positive/negative events (IS 1442/292, OOS 657/85 for
A and B; 940/789 and 354/388 for C; 578/579 and 257/215 for D).

| Variant, horizon | IS diff (raw) | OOS diff (raw) | OOS diff minus QQQ | Verdict |
|---|---|---|---|---|
| A, 5d | +0.75 [+0.01, +1.47] | +0.17 [-0.95, +1.20] | -0.17 [-1.30, +0.75] | no edge (IS did not hold) |
| A, 20d | -0.36 [-1.82, +1.02] | +0.24 [-2.38, +2.68] | -0.41 [-2.43, +1.21] | no edge detected |
| A, 60d | +0.32 [-2.09, +2.70] | +0.07 [-5.44, +5.10] | -1.57 [-5.65, +1.82] | no edge detected |
| B, 5d | +0.35 [-0.25, +0.97] | +0.91 [-0.12, +1.74] | +0.42 [-0.75, +1.31] | no edge detected |
| B, 20d | -0.52 [-1.93, +0.81] | +1.16 [-1.51, +3.46] | +0.24 [-1.68, +1.86] | no edge detected |
| B, 60d | +0.24 [-1.99, +2.56] | +0.90 [-4.88, +6.28] | -0.88 [-5.12, +2.62] | no edge detected |
| C, 5d | +0.38 [+0.01, +0.80] | +0.76 [+0.07, +1.47] | +0.83 [+0.10, +1.52] | supports, but marginal |
| C, 20d | +0.76 [+0.14, +1.39] | +0.48 [-0.87, +1.71] | +0.65 [-0.57, +1.81] | no edge (IS did not hold) |
| C, 60d | +0.96 [-0.40, +2.33] | -0.80 [-4.12, +2.22] | -0.53 [-3.72, +2.31] | no edge detected |
| D, 5d to 20d | +0.14 to +0.19 | +0.47 to +1.28 | -0.04 to +0.10 | no edge detected |
| D, 60d | +2.24 [+0.60, +3.95] | +2.39 [-0.89, +5.48] | +0.05 [-2.93, +3.28] | no edge (IS did not hold after market adjustment) |

What this says.
- The sign of the EPS surprise did not predict drift in large Nasdaq stocks, in either period, at any horizon (variants
  A and B: 12 raw and adjusted cells, none supported). This matches Martineau for large stocks.
- The sign of the reaction-day return (C) predicted the next 5 days in both periods, by about 0.4 to 0.8 pp, with the IS
  interval touching zero (+0.01) and no hold at 20 days in OOS. It is one cell family out of 55. It is not corrected for
  multiple testing and would not survive a strict correction. Call it weak and unconfirmed.
- The top-third against bottom-third surprise at 60 days is large in raw terms (+2.2 and +2.4 pp) but nearly all of
  it disappears once QQQ is subtracted (OOS +0.05). It was market timing, not drift.
- Size: even the best cell is under 1% over 5 days. After 4 bps cost the long leg of C averages about +0.4% over 5 days.
  Rassam's swing target is 10 to 15% net. This is not a standalone edge.
## What a swing trader can use
Nothing here supports buying a beat. The reaction-day return carries a small, unconfirmed 5-day tail. It is weakly
relevant to [[NASDAQ Gap Drift]], which uses a reaction day with a big gap on heavy volume; this test used only the sign
of the return, not the gap size or volume, so it neither confirms nor refutes that strategy. Use earnings dates
mainly as event risk: gaps are the risk, not the drift.
## Data required
`yfinance` earnings dates with estimate and reported EPS (free); daily bars. Cached under `data/cache/learn/fundamentals/`.
A better dataset would be point-in-time consensus and actual (I/B/E/S), which is paid.
## Used by
- Context for `strategies/nasdaq-gap-drift.yaml` (a PEAD proxy). No detector in the DSL yet.
- Related: [[Quality and Profitability]], [[Valuation Ratios]].

## Connections (2026-11-27)
- **Event gaps are tails:** the note's advice (earnings dates are event risk) fits fat tails. See [[Fat Tails and Jarque-Bera]].
- **Dependence in events:** events in the same quarter share one market, so the test resamples whole quarters. That is a response to the dependence [[Autocorrelation and Ljung-Box]] looks for.
- **Close relatives:** the reaction-day gap on heavy volume relates to [[High-Volume Return Premium]]. The small 5-day tail after the reaction day (variant C) is a short-horizon continuation, the opposite of [[Short-Term Reversal]] (hypothesis; not measured against it here).
- **Trials:** 55 cells, one or two significant by chance. See [[Deflated Sharpe Ratio and Backtest Overfitting]].
- **Use:** the surprise sign cannot back a long on large US stocks (measured: no edge in variants A and B). Use earnings dates as an event veto on holding through a report. Market: US (Nasdaq). IDX has no equivalent test here; do not port.

## Measured on IDX (2026-12-10, round 12)
First IDX test, with filing dates from www.idx.id `GetFinancialReport` (23,470 quarterly and annual reports, report
years 2019-2026; the earliest upload time of each) and the announcement return as the surprise (no point-in-time
consensus exists in free data). Rules fixed before the run (`scripts/research/idx_round12/PREREG.md`, N2): buy at the
next open when the two-day return after the filing beats IHSG by a threshold, 3 ATR stop, out after a fixed hold;
IDX fees and slippage; stocks trading Rp 1 bn a day.
On IDX the announcement-return drift beat its control out of sample but stayed below the gates: +0.148R a trade and profit factor 1.23 on 535 held-out trades, +0.081R with one tick of slippage.
Design (d1 2019-07 to 2023): 1 of 9 cells passed, a 3% beat held 60 sessions (690 trades, 37.8% wins against a
31.6% break-even, +0.175R, profit factor 1.32). Holdout (2024-01 to 2026-11, one look): 535 trades, 31.0% wins
(break-even 26.8%), +0.72% a trade against +0.25% for the filings below the threshold. Not a strategy. Tables:
[[2026-12-10 IDX round 12 meta-labeling, exits and new families]]; story: [[2026-12-10 IDX strategies round 12]].
