---
type: research
date: 2026-12-10
markets: [crypto]
status: done
tags: [research, crypto, round-12, paper-ledger, meta-labeling, limit-plans, delisting]
source: claude
updated: 2026-12-10
---

# Crypto strategies round 12 (2026-12-10)

Rassam, 2026-12-10: "improve all of the models ... make all of them profitable with high win rate. look at all
positions, all profits and losses, look at chart move and confluences" and "i want it to have a lot and huge changes
from previous models". This round read every paper trade first, then tried three model types no round had run:
meta-labeling, a learned cross-sectional ranker with a regime-conditional two-sided version, and the delisting short on
two new notice feeds. Rules were frozen in `scripts/research/crypto_round12/PREREG.md` before any test read. Tables:
[[2026-12-10 Crypto round 12 design and holdout]].

## Verdict
- **Nothing passes.** Meta-labeling, the ranker and the Bybit/OKX delisting short all fail their frozen rules. No
  strategy changes status. "Profitable with a high win rate" is not reached by any crypto rule on this data.
- **The paper's +0.104R on 200 intraday limit plans is one crash week, not an edge, a better picker or a simulator
  error.** The research simulator gives the same plans +0.13R; the same mix of plans loses 0.12R a fill on 2020-2026;
  the profit sits in three days when BTC fell 27.8%. D-175 (the bot stopped intraday limit plans) should stand.
- **ICT Sweep CISD POI lost because the strategy loses.** Its 44 paper trades came from one day and sit within one
  standard error of its negative backtests. It was already retired (D-150).

## 1. The paper ledger (read 2026-12-09 21:45 UTC)
264 closed crypto trades, 269 unfilled orders, 10 open orders, 13 open positions (`data/portfolio/paper.json`).

| Group | Trades | Win % | Avg R | Sum R |
|---|---|---|---|---|
| Level limits, intraday | 200 | 46.5 | +0.104 | +20.9 |
| of which long | 112 | 39.3 | -0.064 | -7.1 |
| of which short | 88 | 55.7 | +0.319 | +28.0 |
| ICT Sweep CISD POI (market orders) | 44 | 22.7 | -0.307 | -13.5 |
| Level limits, swing | 5 | | +0.049 | +0.24 |
| No strategy (Rassam's own presses) | 10 | | +0.057 | +0.57 |
| Donchian, Capitulation, Cross-Sectional Momentum, Crash Rebound v2, Trend Pullback | 1 each | 0 | | -4.7 |

- **Every intraday limit plan was opened on 7 days, 2026-11-30 to 2026-12-06.** Day-clustered t +1.10; a day-block
  bootstrap puts the mean between -0.054R and +0.278R (95%) and below zero 9.3% of the time. Shorts alone: t 1.92 on
  the same 7 days.
- **The short profit is three days.** Shorts made +7.5R on 12-02, +10.3R on 12-03 and +11.3R on 12-04: all of their
  +28.0R. BTC (Binance perp, daily) went from 59,668 at the 12-02 open to 43,061 at the 12-05 close: -27.8%.
- **What did not separate winners from losers:** grade (every plan F), R:R (every plan 2.0), liquidity label (thin
  +0.06R long / +0.36R short against modest -0.12R / +0.36R), venue, the agent's confidence (low beat medium on both
  sides). More checks hurt longs: 6 of 6 longs -0.208R on 51 trades, 5 of 6 +0.045R on 58.
- **What looked like it separated, on 7 days:** short at an order block 39 trades +0.680R; short with 6 of 6 checks 43
  trades +0.653R. On history these cells lose (section 3).
- **Stops and targets.** 128 stops, 72 targets. 77 of the 128 stopped trades were at +0.5R or better first and 44 at
  +1R; 41 of them reached the original target within 24 h after the stop. Winners' median adverse move was 0.30R.
  106 trades closed before the protect rule was stored on the trade (stops -1.13R, targets +1.93R); the 94 with it
  stopped at -0.53R and targeted at +1.61R on average.
- **Unfilled:** 258 intraday and 11 swing orders; 235 ended because the price reached the target first, 29 expired,
  5 were dropped. A replay on 1m bars fills 1 of the 258.

Files: `data/results/research/crypto_round12/forensics.json` and `forensics_trades.csv` (`forensics.py`).

## 2. Is the simulator wrong? No
Every paper limit plan (458 intraday, 16 swing) was replayed through D-157's research engine from the ledger's own
limit, stop, target, placement time and expiry, on 1h and on 1m perp bars (`reconcile.py`, `reconcile.json`).

| Intraday, 200 paper fills | 1h, protect | 1h, hold | 1m, protect | 1m, hold |
|---|---|---|---|---|
| Fill agrees with paper | 98.3% | 98.3% | 99.8% | 99.8% |
| Simulated R a paper fill | +0.130 | +0.150 | +0.126 | +0.142 |
| Paper R a fill, funding removed | +0.109 | | | |
| Same sign as paper, both filled | 88.8% | 92.3% | 88.5% | 92.0% |

The 1h research walk does not understate these plans: it scores them a little higher than the paper broker did.
1h stops against 1m stops, fills and fees explain none of the gap with D-157.

## 3. Was it the picker's selection? No
History: round 10's walk of every D-157 intraday plan, 707,093 plans and 327,597 fills, 2020-01 to 2026-11-27, with the
live chart checks (`selection.py`, `selection.json`). All windows here were read before, so nothing is spent.

- **The paper's own mix on history.** Weighting history's cells (side x checks met x level type) by the paper's
  counts gives -0.116R a fill (long -0.096, short -0.140); adding the BTC regime cell gives -0.127R. Short, 6 of 6, order
  block: paper +1.133R on 24 trades, history -0.157R on 1,061 fills.
- **What BTC did next decides a short plan.** History's short fills by BTC's move over the next 72 h (known only
  afterwards): -10% or worse +0.311R (3,539 fills, 2.2% of short fills), -5 to -10% +0.167R, flat -0.108R, +10% or more
  -0.419R. Longs mirror it (-0.460R and +0.184R). The paper shorts' +0.319R is history's crash bucket.
- **How often a week does this well.** Over 361 history weeks with the paper's cell mix, 3.9% of weeks reached the
  paper shorts' +0.319R and 12.7% reached the overall +0.104R.

**Answer to the contradiction.** History is right about the plans; the paper sample is one crash week. D-175 should
stand: no intraday limit plans for the bot. Swing limit plans remain a market-direction bet (D-157).

## 4. ICT Sweep CISD POI: why -0.31R a trade
`ict.py`, `ict.json`. All 44 trades opened on 2026-11-29 between 06:00 and 18:00 UTC, 21 long and 23 short, market
orders, before D-128 made paper run each strategy's own exits.

- Backtests of the same rule: -0.20R (lab, 9,034 in-sample trades), -0.09R (v2), -0.125R (round 3, perps 2020-24).
- Paper -0.307R, standard deviation 1.52R: one standard error is 0.23R even if the 44 trades were independent; they are
  one day. The paper sits 0.46 to 0.94 standard errors below the backtests.
- The missing 48-hour time stop did not cause it: a 1m replay gives -0.264R without it and -0.327R with it (7 trades
  were held past 48 h).
- The bot's 19 trades made -0.728R; the 25 without a bot record +0.014R.

It lost because it has no edge; the paper is a normal draw. Retired D-150; nothing to change.

## 5. New models (frozen rules, PREREG.md)
**F1, meta-labeling the limit plans.** A logistic model per side predicts whether a filled plan wins from 23 facts known
when the plan is made; M2 lets every fact change with the BTC regime and breadth (a regime-conditional, two-sided
model). Shorts failed validation (best -0.082R a fill). Longs passed it (top 10%: +0.069R on 1,579 fills, win 54.7%
against 51.4%) and failed the one holdout look: -0.025R a fill (2x -0.101R), win 51.5% against 52.8% break-even,
PF 0.95, t -0.82, 1,500 fills a year, 2026 -0.083R. The model does rank: its picks beat a random pick of the same days
by 0.09R a fill (0 of 1,000 draws as good). The pool is too poor for ranking to rescue.

**F2, learned cross-sectional ranker.** Weekly, PIT top 100 perps, ridge on twelve ranked features, walk-forward
2022-01 to 2024-06. Market neutral (X1): Sharpe -0.66, -42.6%, 12 short liquidations. Regime-conditional two-sided
(X2: long-only in BTC-up and broad markets, short-only in BTC-down and narrow ones): Sharpe 0.07, +74% in 2022 and
-56% in 2023, drawdown -83%. Both failed design; no holdout look was spent. The ranks are right a little more often
than not; the short leg's squeezes take more than that.

**F3, the delisting short on Bybit and OKX notices** (Dev Board Inbox, round 11 follow-up). The frozen D-173 rule on
159 independent notices shorting the Binance perp: +0.41R (2x +0.16R), win 35.8% against 26.8%, PF 1.53, day t 1.47
on 85 days, -0.10R without the best 5 days: **fails** (t, best days). 2025 +0.80R on 90 trades; 2026 -0.25R on 53.
OKX notices +0.72R, Bybit notices +0.06R. The venue's own Bybit perp is flat (+0.07R on 303). These events cannot
speed the Binance forward test: they fail, and their 2026 is negative. Run by a Sonnet tester; its numbers were
recomputed here from its trade file.

## Recommendations (for the Decision Log; Rassam's call)
1. **D-175 stands** (recommended): the paper profit is the 2026-12-03 to 12-05 crash; history and the simulator agree.
2. **Delisting Notice Short stays a paper forward test at its D-177 size, no speed-up from other venues**
   (recommended): the Bybit/OKX test failed, and its 2026 trades lost.
3. **No new crypto strategy goes to forward testing from this round.**
4. **For the early-exit work (W1):** 60% of stopped intraday limit trades were at +0.5R first and 32% reached the target
   within 24 h after the stop. Round 10 found no exit that turns the plans positive on history; these counts describe
   the paper week only.

## What was not tested
- Meta-labeling of other strategies' signals: the only pools large enough are the retired ICT rules and the limit
  plans, and ICT loses before any filter (declared in PREREG.md).
- Ledger List E items in families past five rounds (Crash Rebound ranks 1-100, Candidate B, Donchian without the
  126-day limit) and holdouts whose design failed (residual momentum, Relative F1): not run, by the round limit.
- 5-minute bars, memecoin and DEX data, market-cap ranks: no free history.
- A fresh-window test of any rule: the only bars after 2026-11-27 are the paper week, and it informed the hypotheses.

## Files
- Code: `scripts/research/crypto_round12/` (`PREREG.md`, `ledger.py`, `fetch.py`, `forensics.py`, `reconcile.py`,
  `selection.py`, `ict.py`, `meta.py`, `xrank.py`, `delist_venues/`, `test_round12.py`).
- Results: `data/results/research/crypto_round12/` (not in git). Bars: `data/cache/round12/` (1m and 1h perp bars for
  the 280 ledger coins), notices: `data/cache/round12_delist/`.

Related: [[Crypto research ledger]], [[2026-12-05 Bot level-limit plans, 2020-2026 backtest]],
[[2026-12-07 Crypto strategies round 10]], [[2026-12-08 Crypto strategies round 11]], [[Crypto Delisting Notice Short]].
