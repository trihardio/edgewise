---
type: concept
status: draft
family: Quant
aliases: ['VIX vs VIX3M', 'Backwardation', 'Contango', 'VIX3M ratio', 'VVIX extremes', 'Volatility term structure']
detector: edgewise.quant.optionsflow:term_ratio, term_state, back_in_contango, trailing_rank (VVIX)
tags: [concept, quant, options, volatility, us]
source: claude
updated: 2026-11-25
---
# VIX Term Structure

## Definition
The VIX measures 30-day implied volatility of the S&P 500; the VIX3M measures 3-month. Normally longer maturity costs more
(**contango**: VIX below VIX3M). When near-term fear exceeds the 3-month level the curve inverts (**backwardation**:
VIX above VIX3M). The ratio `VIX / VIX3M` above 1 is backwardation. This note covers the *ratio and VVIX extremes*; the
VIX itself, handle table and variance premium are in [[VIX]] and [[VIX Decomposition]].
VVIX is the implied volatility of VIX options (vol of vol).

## Objective detection rule
Causal on daily closes, decision at the close, entry next open:
- `ratio_t = VIX_t / VIX3M_t` on dates both exist (`term_ratio`).
- `term_state`: backwardation if ratio > 1 + band, contango if ratio < 1 - band, else flat (band = 0 here).
- `back_in_contango(ratio, min_spell=3)`: True on the first day with ratio < 1 after at least 3 consecutive days above 1.
- VVIX extreme: `trailing_rank(VVIX, 252) >= 0.9` (or `<= 0.1`).

## Parameters
| Name | Default | Notes |
|---|---|---|
| band | 0 | no dead zone |
| min_spell | 3 | fixed before looking at results |
| VVIX rank window and tails | 252, 0.9 / 0.1 | |

## Variants and where schools disagree
- Spot VIX / VIX3M ratio (here, free) versus the **VIX futures** curve (front vs second month; paid or scraped).
- Backwardation as a **stress** signal ("risk is here now": realised vol is high) versus as a **buy** signal (fear
  peaks mean-revert). Both are true on different horizons; direction after the event is what this note measures.
- Whether to wait for the first return to contango (spell ended) or buy inside backwardation.

## Pitfalls
- Small n. Backwardation is rare: 332 of 4,323 days (7.7%) from 2009-09-18, 107 separate spells, 79 independent 10-day
  signals; the "first back in contango" event happened **29 times** in 17 years (26 independent).
- Both indices close at 4:15 pm New York; a US-close signal acts at the next open.
- VIX3M history begins 2009-09-18 (free Cboe csv); VIX/VIX3M before that needs another source.
- VVIX has 61 SPY trading days missing from the free file (59 in 2006).

## Data required
Free: Cboe `VIX_History.csv`, `VIX3M_History.csv`, `VVIX_History.csv` on `cdn.cboe.com/api/global/us_indices/daily_prices/`.

## Evidence
| Source | Finding | Weight |
|---|---|---|
| Simon and Campasano, EFMA 2013 | The VIX futures basis does not forecast spot VIX changes (2006-2011) but does forecast VIX futures returns; trading it earns a harvestable risk premium | Working paper; abstract only |
| Prior vault measurement, [[VIX]] | Backwardation on 10.8% of days (2006-2026): realised vol 30.9 vs 14.3; S&P next-21-day return +1.6% vs +0.8% | Edgewise, full sample, no OOS split |
No peer-reviewed study was found here that tests spot VIX/VIX3M backwardation as a timing signal for equity returns.
Checked 2026-11-25 via web search.

## Measured on Edgewise data (2026-11-25)
Script `scripts/learn_optionsflow.py`; data 2009-09-18 to 2026-11-24, IS/OOS 70/30 (cut 2021-09), entry next open,
non-overlapping samples. All SPY and QQQ, 5/10/20 days.
**H2: backwardation, contango, first day back in contango.**
| Cell (SPY, 10 days) | IS (vs all days) | OOS (vs all days) | Verdict |
|---|---|---|---|
| Backwardation days | +0.83% vs +0.60% (n=59) | +1.67% vs +0.50% (n=19) | inconclusive: n small, IS covers |
| Contango days | mean -0.09 pp vs all | -0.08 pp vs all (n=128) | no edge (contango is 92% of days) |
| First day back in contango | +1.27% vs +0.60%, hit 71% (n=21) | +4.49% vs +0.50%, hit 80% (n=5) | inconclusive: **n=5 OOS** |
QQQ is the same shape: back-in-contango 10-day IS +1.38% vs +0.82% (n=21); OOS +5.07% vs +0.57% (n=5).
At 20 days SPY back-in-contango IS +2.51% vs +1.19% (n=18, interval excludes baseline), OOS +4.86% vs +1.01% (n=5).
Reading: backwardation precedes **higher** average forward returns (fear mean-reverts), the opposite of "backwardation
means sell", and the first-day-back-in-contango event is the strongest and also the rarest. It is a promising lean
that **fails the small-n test**: 21 in-sample and 5 out-of-sample independent events cannot support a trading claim.
**H4: VVIX top decile (rank >= 0.9), 10 days.** 554 days in 164 runs, 119 independent signals.
| Cell | IS | OOS | Verdict |
|---|---|---|---|
| SPY return | +0.39% vs +0.41% (n=80) | +1.30% vs +0.55% (n=38) | no edge (IS flat) |
| QQQ return | +0.59% vs +0.67% (n=80) | +1.54% vs +0.61% (n=38) | no edge (IS flat) |
| SPY / QQQ worst drawdown | deeper IS (-3.7% vs -2.5%; -4.1% vs -2.8%) | about the same OOS (-2.5% vs -2.2%; -3.1% vs -3.1%) | no edge |
At 20 days QQQ: IS +1.37% vs +1.34%, OOS +2.37% vs +1.25% (n=26): inconclusive. VVIX spikes were followed by drawdowns
IS that did not repeat OOS, and returns were mildly better OOS only. This matches the older finding in [[VIX]] that
VVIX above 150 marked a climax rather than a start.
Verdict: **no demonstrated edge in term structure or VVIX; the first-back-in-contango event is the one to track in a
forward log, not to trade.**

## Used by
- [[Options Flow]], [[Put-Call Ratio]], [[Implied Volatility Skew]], [[VIX]], [[VIX Decomposition]]

## Connections (2026-11-27)
- **Tiny samples:** 5 independent out-of-sample events for the strongest cell. See [[Deflated Sharpe Ratio and Backtest Overfitting]].
- **Persistence:** backwardation comes in spells (332 days in 107 spells). Overlapping windows are autocorrelated ([[Autocorrelation and Ljung-Box]]), which is why the note uses non-overlapping samples.
- **Two states:** contango and backwardation are two regimes. See [[Regime Switching Models]]. Sizing from them: [[Volatility Targeting and Managed Portfolios]].
- **A ratio of two vol levels:** VIX / VIX3M behaves like a spread that reverts. Whether it is stationary is an [[Stationarity and Unit Roots]] question not run here (hypothesis). It is not a pairs trade ([[Cointegration and Pairs]] shows pairs failing on IDX).
- **Use:** context for US index risk. Measured: no demonstrated edge. The first-back-in-contango event goes in a forward log only. No IDX use; there is no IDX volatility index.
