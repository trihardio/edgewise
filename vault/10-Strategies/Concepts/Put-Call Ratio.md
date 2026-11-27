---
type: concept
status: draft
family: Quant
aliases: ['Put/call ratio', 'PCR', 'P/C ratio', 'Equity put/call', 'Total put/call', 'Options sentiment']
detector: edgewise.quant.optionsflow:trailing_rank, edgewise.quant.optionsflow:extremes (data: put_call_history)
tags: [concept, quant, options, sentiment, us]
source: claude
updated: 2026-11-25
---
# Put-Call Ratio

## Definition
Put contracts traded divided by call contracts traded, over one day. Cboe publishes it for all products (total), for
single-stock options (equity), for index options (index), and for VIX options. Some sites also publish it by **open
interest** (puts held / calls held), which is a stock of positions and not a flow.

Rule of thumb: a high ratio means a lot of put activity, read as fear; a low ratio reads as complacency. The usual
trading reading is **contrarian**: extreme fear is a buy, extreme calm is a warning. The index ratio is the opposite
in meaning: index puts are mostly portfolio hedges, so a high index ratio is routine, not fear.

The ratio carries **no side**. A put trade can be a buyer protecting a portfolio or a seller collecting premium; the
public Cboe figure cannot tell them apart. Direction needs signed data (see [[Options Flow]]).

## Objective detection rule
Causal, evaluated at the close of day t, filled at the next open:
1. `ratio_t = put volume_t / call volume_t` (equity or total; Cboe daily files).
2. `rank_t = trailing_rank(ratio, 252)`: mid-rank of today's value among the last 252 observations, today included.
3. Fear = `rank_t >= 0.9`. Complacency = `rank_t <= 0.1`. Optional smoothing: 5-day mean before ranking.
A trailing window, not the whole history, because the level drifts (see Pitfalls).

## Parameters
| Name | Default | Notes |
|---|---|---|
| series | equity | Equity is the "retail speculation" read; total mixes in index hedging |
| window | 252 | Trading days. Not tuned |
| hi / lo | 0.9 / 0.1 | Deciles, fixed by the task, not fitted |
| smoothing | 1 or 5 days | Both tested; 5-day mean has fewer, longer episodes |

## Variants and where schools disagree
- **Contrarian** (Simon and Wiggins 2001): fear is a buy. **Informed-flow** (Pan and Poteshman 2006): put buying that is
  *opening* and *buyer-initiated* predicts **falling** prices. These are not opposites: the first is a market-wide
  mood gauge, the second is signed stock-level flow. Same word "put/call", different data, opposite sign.
- Volume ratio versus open-interest ratio. Open interest changes slowly and is dominated by hedges held for months.
- Equity versus index versus total.

## Pitfalls
- **No side.** Volume is activity, not direction.
- **Level shifts.** Volume mix changed (0DTE, weeklies, retail). Cboe's frozen csv (2006-11 to 2019-10-04) and the daily
  JSON (2019-10-07 on) join at the same total volume per day (4.86M vs 5.12M over a year either side), but the mean
  equity ratio moved from 0.66 to 0.57. A trailing rank absorbs this; a fixed threshold such as "above 1.0" does not.
- **Only Cboe's own exchanges**, not the whole US market (the Cboe file header says so; 4.9M contracts a day in 2018-19,
  9.4M on 2025-01-02, cause not checked).
- **Expiry and index events** (quad witching, index rebalances) spike the ratio with no sentiment content.
- Overlapping forward windows: a 10-day forward return after a decile-day is not independent of the next signal day.

## Data required
Free: `cdn.cboe.com/resources/options/volume_and_call_put_ratios/{total,equity,index}pc.csv` (2006-11-01 to 2019-10-04,
frozen) and `cdn.cboe.com/data/us/options/market_statistics/daily/<date>_daily_options` (2019-10-07 on, one JSON per day,
volume and open interest, 403 on non-trading days). The frozen files are still served; the daily JSON takes ~1,800
requests to build (about 6 minutes with 16 threads), cached afterwards. Signed trade data (Pan and Poteshman) comes from
Cboe's paid open-close files and is **not free**.

## Evidence
| Source | Finding | Weight |
|---|---|---|
| Pan and Poteshman, *RFS* 19(3), 2006, 871-908 | Put/call ratio built only from **buyer-initiated, opening** volume: lowest-ratio quintile beats highest by more than 40 bp next day and more than 1% next week, risk adjusted. Fades over weeks. Stronger where informed traders and leverage are higher. | Peer-reviewed; abstract checked; needs signed Cboe data |
| Easley, O'Hara and Srinivas, *JF* 53(2), 1998, 431-465 | Signed option volume has information about future stock prices; the unsigned total does not (from a secondary summary; Pan and Poteshman note the significant results are mostly contemporaneous) | Peer-reviewed; abstract page not reached `(partly unverified)` |
| Simon and Wiggins, *J. Futures Markets* 21(5), 2001, 447-462 | VIX, put/call ratio and the TRIN act as contrarian signals for S&P futures at 10, 20, 30 days, 1989-1999; buying when "fear" is high beat in a second-half out-of-sample test | Peer-reviewed; abstract only; catalogue author lists differ `(unverified)` |
Sources checked 2026-11-25 on EconPapers and the publishers' abstract pages.

## Measured on Edgewise data (2026-11-25)
Script: `scripts/learn_optionsflow.py`; numbers: `vault/10-Strategies/assets/concepts/learn-optionsflow.json`.
Cboe volume 2006-11 to 2026-11 (5,048 days, no missing trading day), first usable rank 2007-11. SPY and QQQ daily,
signal at close, entry next open, adjusted prices, IS = first 70% (to about 2021), OOS = last 30%.
Independent signals (10-day non-overlap): equity P/C top decile 186, bottom decile 193 (331 and 350 separate runs).

Headline cell, equity P/C raw, top decile, 10 days, non-overlapping:
| Asset | IS n | IS mean vs all days | OOS n | OOS mean vs all days | Hit rate OOS vs all | Verdict |
|---|---|---|---|---|---|---|
| SPY | 120 | +0.11 pp | 65 | +0.29 pp | 63% vs 61% | no edge |
| QQQ | 120 | +0.11 pp | 65 | +0.29 pp | 65% vs 59% | no edge |
Bottom decile (complacency), 10 days: SPY IS +0.15 pp, OOS -0.02 pp; QQQ IS +0.10 pp, OOS -0.05 pp: no edge.
All 48 cells tried (equity and total, raw and 5-day mean, SPY and QQQ, 5/10/20 days, both tails): **none "supports"**.
The sign leans the contrarian way for the top decile (higher mean than baseline in most cells) but every interval covers
the baseline. One cell (total P/C top decile, SPY, 10 days) is significant OOS only (+1.11% vs +0.55%, interval
+0.26 to +1.98) and not IS: inconclusive. With 48 cells, one or two such hits are what chance gives.
Open-interest ratio: exists only from 2019-10-07 (1,795 days, about 179 independent 10-day windows), not split or tested.
Verdict: **no tradable edge found in the daily put/call ratio for SPY or QQQ.** See [[Options Flow]] for the long-entry
filter test.

## Used by
- [[Options Flow]], [[Implied Volatility Skew]], [[VIX Term Structure]], [[VIX]], [[Mean Reversion Extremes]]

## Connections (2026-11-27)
- **Level shifts:** the mean equity ratio moved from 0.66 to 0.57 across the two Cboe files, so a fixed threshold fails. This is a non-stationary level, which is why the note ranks it against a trailing window. See [[Stationarity and Unit Roots]].
- **Trials:** 48 cells, none supported. See [[Deflated Sharpe Ratio and Backtest Overfitting]].
- **Mood vs reversal:** the contrarian reading ("fear is a buy") is a market-wide reversal idea in the same spirit as [[Short-Term Reversal]] (hypothesis, not tested here).
- **Data:** the signed version needs trade-level data. See [[Market Data Levels (L1 L2 L3)]].
- **Use:** US only (Cboe volume). Measured: no tradable edge on SPY or QQQ. It cannot back a confluence. No IDX or crypto use.
