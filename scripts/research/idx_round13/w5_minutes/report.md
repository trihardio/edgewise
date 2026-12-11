<!-- Saved by the lead from W5's hand-back, 2026-12-11 (the subagent could not write this file). -->

W5 (round 13): IDX minute bars, hand-back, 2026-12-11

**Both parts failed at the design stage.** No Part 1 entry variant and no Part 2 cell met the bar written in the prereg, so no finalist was named and neither holdout was looked at. Both holdouts are still untouched: Part 1 has 353 signals and Part 2 has 5,512 trades over its 12 cells, all dated 2022-07-01 to 2023-01-06. `looks.json` records that no look was taken.

**I could not save `report.md`.** The tool refused to let a subagent write a report file. The text below is that report; please save it in `scripts/research/idx_round13/w5_minutes/` if you want it on disk.

## 1. What earlier rounds already tested
| Topic | Earlier rounds | New here |
|---|---|---|
| Buying below the signal price | Round 7: daily-bar limits placed 0.25 or 0.5 of the way to the stop, live 5 sessions. They mostly fill on trades that go on to lose; 1 of 14 versions was kept and then failed its look | First look at the real price path inside the fill day: retest, VWAP, close and next-morning entries |
| Buy-stop entry | Round 8 rule E2 (one tick over the signal high, 2 sessions), adopted under D-165 | Checked against the minute bars |
| Short holds on IDX | Rounds 3-5 on hourly bars (opening-range break, prior-day high, VWAP reclaim, RSI-2, sweep, squeeze, gap-down, 20-day high): none clears +0.4% net after one session | Closing-auction families (BSJP, closing markdown) and a session-2 VWAP reload, which hourly bars cannot see |

## 2. What ran
The prereg is `scripts/research/idx_round13/w5_minutes/PREREG.md`. Its sha256 (`7e1c9c81…`) was recorded before any result was read.

**Bar checks (`days.py`, `sanity.json`)**
- 787 files; PLAS and SCPI are empty; no zero prices remain after the loader.
- The trading clock, as measured: session 1 ends 11:29, session 2 starts 13:30, continuous trading ends 14:49, the closing print is at 15:00.
- 19.5% of stock-days have no closing print. Among names trading at least Rp 10 bn a day this falls to 1.1%.
- Minute volume matches the app's daily volume (median ratio 0.99 to 1.00).

**A data problem in the app's daily bars**
- On liquid names, the daily open is more than one tick away from the first minute print on 23% of days. 39% of those mismatched opens are copies of the prior close.
- As a result, the daily high is off by more than a tick on 8% of liquid days.
- What this does to the engine in the window:
  - 8 buy-stop fills it records never triggered on the minute bars.
  - 7 fills actually triggered a day earlier than it records.
  - Of 115 orders it let expire, 19 did trigger on the minute bars.
- Separately, the engine's slippage tick is taken from the dividend-adjusted price, not the traded price.

**Part 1**
- One official engine pass per stock, using the round 12 `collect.py` settings, over 686 stocks (the round 6 universe that has minute files).
- 834 trades fall in the window; 747 signals were kept.
- My exit replay reproduces the engine to within 1e-14 R on 819 of the 834 trades. The other 15 differ only by Turtle's lot rounding at its 4R partial exit (at most 0.0125R). Exit reasons match 100%.
- Every variant is compared with V0, the baseline fill computed on the minute bars. Each variant keeps the strategy's own 3 ATR stop distance from its own fill, the same convention as `engine.run`.

**Part 2**
- 12 cells. Universe: names with a 20-session mean value traded of at least Rp 10 bn and a prior close of at least Rp 100. That gives a median of 166 names a day.
- Rules are worded relative to the session (first bar, last bar before the close); fills are simulated on 1-minute bars.
- The lower price limit (ARB) was 7% for the whole window, 2020-03-09 to 2023-06-04 (sources below). Locks at the upper and lower limits are modelled.

## 3. Results on the design set (entries 2021-11-01 to 2022-06-30)

**Part 1:** the seven strategies pooled, 394 signals on 125 days across 172 stocks. R is per signal, and an unfilled signal counts as 0R. "Change" is variant minus V0 on the same signal; brackets are the 5th to 95th percentile of a bootstrap clustered by day.

| Entry | Fill rate | Price gain (ticks / R) | R per signal | Win % (break-even %) | Profit factor | Change in R [p05, p95] | Change at 2x costs | Change without best 5% of symbols | +4R winners missed |
|---|---|---|---|---|---|---|---|---|---|
| V0 baseline | 100% | 0 | +0.491 | 27.4 (16.2) | 1.96 | – | – | – | 0 of 47 |
| V1 limit at the trigger, to the close | 90.6% | +2.24 / +0.091 | +0.450 | 27.7 (16.0) | 2.02 | −0.041 [−0.152, +0.050] | +0.018 | −0.091 | 9 |
| V2 same, else buy at the close | 99.7% | +0.77 / +0.049 | +0.523 | 28.5 | 2.07 | +0.031 [−0.002, +0.066] | +0.060 | −0.005 | 1 |
| V3 limit at VWAP | 94.2% | +1.10 / +0.053 | +0.470 | 28.8 | 2.02 | −0.021 [−0.103, +0.051] | +0.037 | −0.065 | 6 |
| V4 buy at the close if it holds the trigger | 42.1% | −7.7 / −0.22 | +0.361 | 30.7 | 2.68 | −0.131 [−0.325, +0.044] | −0.059 | −0.203 | 25 |
| V5 next-morning limit, else market | 92.6% | −0.38 / +0.024 | +0.537 | 29.3 | 2.15 | +0.045 [−0.026, +0.119] | +0.084 | −0.023 | 0 |

- **V0 itself:**
  - By year: Nov-Dec 2021 +0.886R (149 signals), 2022 H1 +0.251R (245 signals).
  - +4.63% net a trade on average; 23.1% of trades reach +3% net.
  - Demo-account max drawdown 39.8%.
- **No entry beats a random fill.** The control that fills at a random minute after the trigger averages +0.512 (95th percentile +0.55), above V0 itself, and no variant clears it.
- **Lower prices don't pay.** Price comes back to the trigger on 9 of 10 signals, but the saving is about 2 ticks (0.09R), and the limit misses 9 of the 47 trades that ran past +4R.
- **Nothing qualified.** Not one variant had a positive change with a positive 5th percentile. V2 (5th percentile −0.002) and V5 (−0.026) came closest. Neither stays positive without its best symbols.
- **In liquid names the strategies lose.** Restricted to the live scan's floor (20-session mean value of at least Rp 5 bn, 244 signals), V0 makes −0.055R a signal: profit factor 0.90, win rate 21.7% against a break-even of 23.6%. In this window the daily strategies' edge sits in names below that floor.

**Part 2:** every cell loses, either before costs or because of them. Planned reward:risk is 1.9 to 2.0 in every cell.

| Cell | Trades | Per month | Win % (break-even %) | Mean R [p05, p95] | Profit factor | Net % | Gross % | At 2x costs (R) |
|---|---|---|---|---|---|---|---|---|
| F1 BSJP, up 3%, buy at the close | 771 | 96 | 22.6 (47.3) | −0.675 [−0.79, −0.57] | 0.33 | −1.53 | −0.28 | −1.23 |
| F1, up 3%, limit | 217 | 27 | 30.4 (49.2) | −0.412 [−0.55, −0.27] | 0.45 | −0.94 | −0.17 | −0.76 |
| F1, up 5%, close / limit | 455 / 106 | 57 / 13 | 24.4 / 30.2 | −0.668 / −0.441 | 0.38 / 0.48 | −1.52 / −1.04 | −0.25 | −1.23 / −0.79 |
| F2 closing markdown, m=1, all / uptrend | 2010 / 964 | 251 / 121 | 50.2 / 49.2 (BE 66-67) | −0.84 / −0.97 | 0.51 / 0.47 | −0.35 / −0.41 | +0.26 / +0.19 | −2.2 / −2.3 |
| F2, m=3, all | 411 | 51 | 54.3 (58.7) | −0.166 [−0.39, +0.05] | 0.84 | −0.09 | **+0.49** | −0.99 |
| F2, m=3, uptrend | 223 | 28 | 50.2 (59.1) | −0.339 | 0.70 | −0.26 | +0.31 | −1.19 |
| F3 session-2 VWAP reload, up 2%, exit at close / next morning | 492 | 62 | 23.0 / 25.8 | −0.867 / −0.820 | 0.19 / 0.33 | −1.16 / −1.10 | −0.30 | −1.5 / −1.4 |
| F3, up 4%, exit at close / next morning | 268 | 34 | 24.6 / 26.5 | −0.755 / −0.684 | 0.23 / 0.39 | −1.34 / −1.20 | −0.45 / −0.40 | −1.3 / −1.2 |

Demo-account drawdowns run from 39% to 100%. I also ran random-entry controls on these two cells' design trades, for context only (a deviation from the prereg, see below):
- **BSJP is no better than buying any liquid close.** F1 (up 3%, buy at the close) makes −0.675R. The same stock on a random day makes −0.641 (95th percentile −0.569); a random stock on the same day makes −0.602.
- **The closing-markdown signal is real but smaller than the costs.** F2 (m=3) makes −0.166R, against −1.17 and −1.43 for the two controls. The controls pay about one extra tick (roughly 0.37R), so F2 still leads by about 0.6R. Its gross reversal is +0.49% a trade, against about 0.4% in fees plus a tick on stop and time exits.

## 4. PASS
None.

## 5. Not tested, and why
- **The holdouts:** no finalist, as the prereg requires; both stay clean.
- **F2 with a larger markdown threshold or a wider target:** this is the only idea with a gross edge, but it is a new design and needs a new prereg.
- **Auction and order mechanics:** queue position and partial fills in the opening and closing call auctions, and whether broker-side stop orders fill like the engine assumes.
- **Per-strategy decisions in Part 1:** each strategy has only 25 to 105 design signals; the figures are shown in `p1_design.md` but nothing was decided on them.
- **Live scan feasibility:** not assessed, since there is no finalist. I did not check whether Yahoo's live 5-minute bars keep the 16:00 closing print separate from the last continuous bar.
- **Survivorship:** the Kaggle stock list is the 2023 listing, so names delisted before then are missing.

## 6. Deviations from the prereg
1. Random-entry controls were run, for context only, on two cells that were not finalists (F1 up 3% close, F2 m=3 all), using design trades only. No verdict changed.
2. 12 Part 1 signals have no minute bars on the signal day (it falls before 2021-11-01). For these I used the fill day's adjustment ratio instead of dropping them.
3. The control code first identified trades by their row within a cell. I fixed it to the global row before any control ran.
4. F3 counts a fill when session 2 opens at or below the limit, without requiring the price to trade through it by a tick. This is the rule the prereg wrote for V5.
5. **Side effect on the shared cache:** `days.py` read the app's daily bars through `idx_round6_harness.bars`. For up to 32 stocks not already cached, `load_ohlcv` downloaded them from Yahoo and wrote new files under `data/cache/` (2009-01-01 to 2026-11-28 window, e.g. IDX-PTPP, IDX-WSBP). Other workstreams may have written some of those 32. `part1.py` downloaded nothing.

## 7. Files
- Scripts in `scripts/research/idx_round13/w5_minutes/`: `PREREG.md`, `days.py`, `part1.py`, `part2.py`, `stats.py`, `p1_report.py`, `p2_report.py`.
- Results in `data/results/research/idx_round13/w5_minutes/`:
  - Bar checks: `days.parquet`, `sanity.json`
  - Part 1: `p1_signals.parquet`, `p1_recon.parquet`, `p1_ctrl.npz`, `p1_collect.json`, `p1_run.log`, `p1_design.md`, `p1_design.json`
  - Part 2: `p2_trades.parquet`, `p2_design.md`, `p2_design.json`, `p2_ctrl_F1_X3_moc_design.parquet`, `p2_ctrl_F2_m3_all_design.parquet`
  - Bookkeeping: `finalists_p1.json` and `finalists_p2.json` (both empty), `looks.json` (no look taken), `prereg.sha256`

Sources for the 7% lower-limit window:
- market.bisnis.com, 2022-06-17: https://market.bisnis.com/read/20220617/7/1544935/ini-alasan-bei-pakai-strategi-arb-asimetris-7-persen-selama-pandemi
- katadata.co.id: https://katadata.co.id/syahrizalsidik/finansial/64263cfd109b9/bei-berlakukan-batasan-auto-reject-bawah-15-mulai-5-juni-2023

**Not checked, and risks:**
- The minute-bar results cover one 14-month window, mostly 2022, so a single market regime.
- The app's daily-open problem (point 2) affects every IDX daily backtest's gap and next-open fills, not only this window. It is worth a separate audit.
