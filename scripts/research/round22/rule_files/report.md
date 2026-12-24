# Lab rule_files: the 41 rule files, round 22 (24 December 2026)

**Result in three lines.** None of the 41 files is a book worth real attention on its own: the IDX ones made 0 to 17% a year since 2010, every ICT file loses every year, and all
the crypto trend profit is 2020 and 2021. Better gates and exits did not save them; buying on *every* day the condition holds, instead of only on the breakout day, did. That is one new file,
**IDX Year-High Leaders** (34.9% a year, rolling), and it is the same bet as the 52-week Leaders book already on paper. A second one, **IDX Opening Range Break v4**, is a long shot that needs an app change.

An earlier agent's work was supposed to be here. The folder did not exist, so everything was built today.

## What was built
- All 41 files run through the app's own signals. A fast trade walker gives the same trades as the app's engine: 3,915 daily IDX, 343 Nasdaq, 163 hourly and then 384 trades of the two new files, 0 different.
- IDX: stocks as listed each day with dead names in, median value traded at least Rp 1 billion, one Rp 100 million account, lots, 5% of volume, 0.15% and 0.25% fees, one tick a side, price-limit locks.
  Crypto: the top 100 coins of each date, 168 dead ones in, real funding. Nasdaq: members on each date (65 of 278 have no prices).
- For every daily file 108 versions of gate, exit and strength (crypto 50, Nasdaq 15), chosen each 1 January from earlier years only; the round 21 do-not-hold list; 225 hourly versions on two periods. 2,894 versions in all (`trials.csv`).

## The two new files (`yaml/`, both pass `lemma validate`)
**1. IDX Year-High Leaders. Tier WIN, but the SAME BET as 52-week Leaders (0.73 daily).** Daily, long only. Buy at the next open whenever all hold: IHSG not in the bear regime; 12-month gain above 3 times
the yearly swing (`roc(close,252) / hist_vol(close,250,242) > 3`); close within 5% of the highest close of 250 sessions; 50-day average above the 200-day; close above the 50-day; up less than 20% in 5 sessions.
Sell at the next open after a close 2.5 ATR(22) under the highest close of 22 sessions or under the 100-day average. Stop 5 ATR(14). Ten slots of 10%, same-day signals in random order.

| Rolling choice, 1x, after costs | 2013 | 14 | 15 | 16 | 17 | 18 | 19 | 20 | 21 | 22 | 23 | 24 | 25 | 26 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| % | 20.5 | 6.6 | 1.3 | 74.2 | 34.8 | 8.8 | 25.2 | 1.4 | 183.3 | 20.0 | 5.9 | 58.9 | 154.9 | 5.7 |

- **34.9% a year, Sharpe 1.70, worst fall 23.4%** (middle of 7 accounts, 32.5 to 39.0). Since 2022 41.1%. Without 2021 27.4%, without 2025 28.4%. The exact file as delivered: 33.9%, 1.82, 27.1 (9 accounts, 29.7 to 35.8).
- Green: 47% of days (53% of invested days), 53% of weeks, 56% of months; worst day -9.5% (28 January 2026). 38% of trades win, +0.34R, average win +34.8%, average loss -9.6%, held 23 sessions.
- Luck checks at equal sizing (2% risk, 10% positions, file 29.3%): random stocks near their high 6.5 to 16.8%, near the high with strength under 3 1.3 to 8.3%, any stock in an uptrend -2.1 to 10.1%, any stock -15 to -3%. IHSG 4.3%.
- Costs doubled 23.1% with a 39.9% fall, tripled 13.1% with 56.9%. One session late 30.1%.
- What could break it: 2016, 2021, 2024 and 2025 made nearly all of it; floors 3 and 4 were added to the search after the first grid (floor 1 gives a median of 16.6% over its versions, 2 25.4%, 3 30.8%, 4 28.4%).
  The app's paper size (1% risk, 20% positions) makes 18.2%, so set the risk as the file says.
- Today: IHSG has been in the bear regime since April 2026. The last buy signal was 6 April. It will hold cash until that turns.
- Live source: the daily IDX bars the app already has. Nothing new is needed.

**2. IDX Opening Range Break v4. Tier MOONSHOT.** v3's hourly entry, only while IHSG is in the bull regime, stop 5 ATR(14), sold on a close 6 ATR(70) under the highest close of 70 bars, 1% risk, positions up to 20%.
- June 2020 to January 2023: 25.2% a year, Sharpe 1.63, worst fall 11.1, +0.65R (t by day 2.0). April 2025 to December 2026: 73.0%, 2.85, 14.4, +1.06R (t 3.3). Both joined: 41.8%, 2.16, 14.4. By year 63.8, 18.5, -6.5 | 128.0, 8.7.
- Not clean: v3's entries were written on the 2025-26 bars, the exit was chosen on 2020-22, the bull gate after seeing both. 161 entry days, and 2025's came between July and January 2026. Without its five best entry days an average day makes +0.9% in the first period and +5.3% in the second.
- Random hours in the same strong-stock state, same exit: +0.41R and +0.56R, so about half is the state, not the opening range. An hour late 25% and 72%; costs doubled 15% and 54%.
- Different from every older book (0.41 with Foreign Tide). With Year-High Leaders 0.26: half each on the same days Sharpe 2.95 against 2.51 and 2.16.
- **Needs an app change**: the Tester and the paper exits sell every hourly trade at its first profitable close after 5 days and at any price after 15 days. The files say neither. Those limits cut the nine files from +0.56R and +0.36R to +0.10R and +0.11R a trade. They come from Rassam's wish for trades of about a week, so it is his choice.

## What the three changes did to the old files
- **Market gate:** "not in a bear market" helps a little, "more than half of the stocks rising" hurts most. Choosing gate and exit each year took the average file from 10.6% to 7.9% a year, Sharpe 1.16 to 0.96. Leave the files as they are.
- **Exit that lets winners run:** a 2.5 to 3.5 ATR trail with a wide stop is the best family (mean Sharpe 0.87 against 0.75 as written), but no old file with it comes near the new one. On hourly files the slow trail matters much more (mean Sharpe 1.02 and 1.74 against 0.75 and 0.91).
- **Do-not-hold list (since 2022):** +2.0 points a year on average, 12.1% to 14.1%, t 1.9, better than 97% of random lists of the same size on the six best files. Biggest help for Recovery Leaders (+11.0). It hurts Elliott v11 (-3.2) and the gap-down file (-1.7).
  The rule language cannot say it yet; a function such as `do_not_hold()` over the list in `src/lemma/forwardtest/idx_ban.py` would.

## Verdict on all 41
**Mark "do not trade" (they still show as backtesting or spec):** idx-foreign-accumulation, idx-intraday-gap-down-reversal-v3, idx-turtle-breakout-sweep (v2 is better), nasdaq-gap-drift, nasdaq-harmonic-prz-swing, and as graded today idx-intraday-prior-day-high-break-v3, rsi2-snapback-v3, sweep-reclaim-v3 and vwap-reclaim-v3.
**Already retired or rejected, rightly:** the four ICT files, the five crypto trend and rebound files, 52w v8, v9 and alt-v3, calm v3 and v4, elliott v10, harmonic v2, the daily gap-down and prior-day-high files, hourly gap-down v4.
**Hand over:** idx-52w-high-hold-v10 and alt-v4, on paper now at 10 to 11% a year, to Year-High Leaders.
**Keep:** idx-recovery-leaders (best of the 41, one losing year since 2010, and the least like any book), crypto-delisting-notice-short, idx-intraday-opening-range-break-v3, near-high squeeze, turtle v2; calm v5 and elliott v11 as weaker cousins.

Returns are % a year after costs. IDX, Nasdaq since 2010, crypto since 2018, foreign accumulation and ICT since 2022.

| File | Status today | Trades, win, R | A year / Sharpe / worst fall | Since 2022 | At 2x costs | Gate and exit chosen yearly (same years as written) | Do-not-hold list | Verdict | Covered better by |
|---|---|---|---|---|---|---|---|---|---|
| idx-52w-high-hold-alt-v3 | retired | 1091, 36%, +0.37 | 12.4 / 0.8 / 31.9 | 11.7 | 6.6 | 9.3 / 0.73 (12.5 / 0.8) | +3.0 | retired: stay | 52-week Leaders (r19) |
| idx-52w-high-hold-alt-v4 | forward-testing | 636, 36%, +0.34 | 10.2 / 0.78 / 24.6 | 8.9 | 3.2 | 6.1 / 0.52 (10.6 / 0.82) | +1.3 | hand over to Year-High Leaders | 52-week Leaders (r19) |
| idx-52w-high-hold-v10 | forward-testing | 768, 40%, +0.36 | 11.0 / 0.83 / 27.0 | 12.1 | 5.5 | 7.1 / 0.6 (11.0 / 0.83) | +0.3 | hand over to Year-High Leaders | 52-week Leaders (r19) |
| idx-52w-high-hold-v8 | retired | 1319, 38%, +0.29 | 9.6 / 0.67 / 35.7 | 11.6 | 2.7 | 9.1 / 0.69 (9.3 / 0.64) | +4.5 | retired: stay | 52-week Leaders (r19) |
| idx-52w-high-hold-v9 | retired | 1347, 32%, +0.32 | 9.3 / 0.59 / 36.9 | 16.1 | -3.7 | 9.1 / 0.69 (10.1 / 0.64) | +7.4 | retired: stay | 52-week Leaders (r19) |
| idx-calm-uptrend-v3 | rejected | 1462, 23%, +0.19 | 8.8 / 0.63 / 38.9 | 17.4 | -0.6 | 3.7 / 0.37 (9.3 / 0.66) | +1.4 | rejected: stay | 52-week Leaders (r19) |
| idx-calm-uptrend-v4 | retired | 1425, 22%, +0.20 | 10.0 / 0.68 / 36.2 | 13.5 | 0.2 | 3.9 / 0.38 (9.7 / 0.65) | +0.9 | retired: stay | 52-week Leaders (r19) |
| idx-calm-uptrend-v5 | backtesting | 823, 26%, +0.41 | 15.8 / 1.05 / 35.3 | 16.0 | 8.5 | 11.9 / 0.96 (13.8 / 0.94) | +0.4 | keep as a weaker cousin | 52-week Leaders (r19) |
| idx-daily-gap-down-reversal | rejected | 514, 41%, +0.13 | 2.5 / 0.34 / 25.6 | 7.6 | -0.3 | 4.7 / 0.35 (3.2 / 0.4) | -1.7 | rejected: stay | IDX Vote Book (r20) |
| idx-daily-prior-day-high-break | rejected | 5019, 42%, +0.07 | 5.3 / 0.5 / 32.8 | 10.2 | -3.6 | 9.9 / 0.94 (6.3 / 0.58) | +1.2 | rejected: stay | IDX Vote Book (r20) |
| idx-elliott-wave3-swing-v10 | rejected | 911, 28%, +0.27 | 9.5 / 0.73 / 32.5 | 5.7 | 7.0 | 6.6 / 0.56 (10.7 / 0.82) | +0.1 | rejected: stay | 52-week Leaders (r19) |
| idx-elliott-wave3-swing-v11 | backtesting | 594, 30%, +0.56 | 16.6 / 1.12 / 32.1 | 14.1 | 12.6 | 7.7 / 0.64 (15.2 / 1.05) | -3.2 | keep as a weaker cousin | 52-week Leaders (r19) |
| idx-foreign-accumulation | backtesting | 841, 20%, +0.08 | 7.0 / 0.54 / 23.6 | 7.0 | 3.7 | 2.4 / 0.35 (1.8 / 0.25) | +4.0 | **DO NOT TRADE** | Foreign Tide (r20) |
| idx-harmonic-prz-swing-v2 | rejected | 96, 36%, +0.06 | 0.0 / 0.03 / 14.8 | -0.8 | -0.5 | 0.9 / 0.14 (0.2 / 0.08) | +0.2 | rejected: stay | none |
| idx-near-high-squeeze-release-momentum | backtesting | 515, 42%, +0.58 | 12.0 / 1.12 / 17.6 | 10.1 | 7.9 | 8.6 / 0.9 (7.2 / 0.76) | +1.2 | keep | Foreign Tide (r20) |
| idx-recovery-leaders | backtesting | 662, 40%, +1.04 | 12.7 / 1.34 / 16.1 | 28.4 | 10.0 | 9.1 / 1.3 (12.9 / 1.37) | +11.0 | **KEEP, best of the 41** | none, most distinct (0.40) |
| idx-turtle-breakout-sweep-v2 | rejected | 1318, 38%, +0.41 | 15.2 / 1.08 / 35.4 | 13.1 | 10.7 | 9.8 / 1.06 (18.1 / 1.27) | +3.4 | keep instead of v1 (rejected today) | Foreign Tide (r20) |
| idx-turtle-breakout-sweep | backtesting | 1127, 38%, +0.36 | 10.5 / 0.85 / 29.5 | 7.4 | 6.6 | 9.3 / 1.07 (12.9 / 1.05) | +1.3 | **DO NOT TRADE**, v2 is better | Foreign Tide (r20) |
| crypto-crash-rebound-v2 | retired | 957, 64%, +0.29 | 13.0 / 0.58 / 35.6 | 19.9 | 11.2 | -9.6 / -0.08 (22.2 / 0.86) | - | retired: stay | Cascade Rebound |
| crypto-squeeze-breakout | retired | 1653, 33%, +0.87 | 43.8 / 1.02 / 55.0 | -6.0 | 41.8 | 44.2 / 1.11 (54.4 / 1.14) | - | retired: stay | Coin Rotation (r19) |
| crypto-trend-donchian-v3 | retired | 2450, 24%, +0.91 | 32.3 / 0.82 / 66.0 | -9.0 | 28.7 | 35.3 / 0.88 (13.1 / 0.5) | - | retired: stay | Coin Rotation (r19) |
| crypto-trend-donchian | retired | 2448, 34%, +0.71 | 25.0 / 0.7 / 83.9 | -25.5 | 22.6 | 25.5 / 0.71 (4.9 / 0.36) | - | retired: stay | Coin Rotation (r19) |
| nasdaq-gap-drift | backtesting | 419, 44%, +0.23 | 3.9 / 0.44 / 17.5 | 4.7 | 3.0 | 1.8 / 0.47 (5.3 / 0.59) | - | **DO NOT TRADE** | none; QQQ made 18.3 |
| nasdaq-harmonic-prz-swing | spec | 522, 39%, +0.14 | 3.4 / 0.37 / 20.8 | 1.7 | 2.8 | 0.9 / 0.15 (3.5 / 0.37) | - | **DO NOT TRADE**, random entries made 6.6 | none |
| nasdaq-oversold-reversal | backtesting | 995, 74%, +0.16 | 5.9 / 0.7 / 16.8 | 6.2 | 5.5 | 4.3 / 0.46 (6.3 / 0.69) | - | weak, wins 74% | Discount Snapback (r19) |
| crypto-trend-donchian-v7 | retired | 2971, 14%, +0.97 | 32.0 / 0.74 / 79.3 | -9.2 | - | - | - | retired: stay | Coin Rotation (r19) |
| crypto-listing-decay-short | backtesting | 423, 61%, +0.21 | 11.6 / 0.85 / 15.3 | 15.3 | - | - | - | keep, weaker than the book | Listing Short 2 |
| crypto-delisting-notice-short | backtesting | 151, 32%, +1.10 | 19.1 / 1.42 / 10.6 | 19.1 | - | - | - | **KEEP** (64 days of evidence) | is a book already |
| ict-sweep-cisd-poi-v2 | retired | 14257, 47%, -0.17 | -13.9 / -5.64 / 52.1 | - | - | - | - | retired: stay, loses every year | none |
| ict-sweep-cisd-poi-v3 | retired | 16240, 28%, -0.27 | -20.0 / -5.09 / 66.5 | - | - | - | - | retired: stay, loses every year | none |
| ict-sweep-cisd-poi-v4 | retired | 18590, 44%, -0.29 | -24.6 / -8.36 / 74.6 | - | - | - | - | retired: stay, loses every year | none |
| ict-sweep-cisd-poi-v5 | retired | 2478, 44%, -0.29 | -4.3 / -4.31 / 19.5 | - | - | - | - | retired: stay, loses every year | none |

| Hourly file | Status today | Trades | R 2020-22, 2025-26 | A year / Sharpe / worst fall, both windows | With the app's 5 and 15 day limits | Slow trail, bull market only | Verdict |
|---|---|---|---|---|---|---|---|
| idx-intraday-abcd-reversal-v3 | backtesting | 97 | +0.81, +1.07 | 18.7 / 1.48 / 12.1 | 4.2 / 0.70 / 9.5 | 4.9 / 0.68 / 13.1 | too few days (68) to say |
| idx-intraday-gap-down-reversal-v3 | backtesting | 655 | -0.13, -0.67 | -0.5 / 0.15 / 66.0 | -10.4 / -0.46 / 56.5 | 19.6 / 1.19 / 15.8 | **DO NOT TRADE** |
| idx-intraday-gap-down-reversal-v4 | rejected | 838 | +0.01, +0.04 | -2.8 / -0.02 / 41.7 | -11.7 / -0.59 / 59.0 | 19.6 / 1.19 / 15.8 | rejected: stay |
| idx-intraday-opening-range-break-v3 | backtesting | 667 | +1.12, +1.01 | 38.8 / 1.67 / 25.4 | 21.9 / 1.29 / 21.7 | 46.3 / 2.36 / 14.4 | **KEEP** (+0.35R, +0.50R as graded); v4 once the limits can be lifted |
| idx-intraday-prior-day-high-break-v3 | backtesting | 656 | +0.89, +0.45 | 22.2 / 1.10 / 26.7 | 8.5 / 0.57 / 24.8 | 12.1 / 0.92 / 26.2 | **DO NOT TRADE as graded** (+0.05R in 2025-26) |
| idx-intraday-rsi2-snapback-v3 | backtesting | 1202 | +0.69, +0.30 | 37.7 / 1.26 / 42.3 | -2.9 / -0.07 / 33.9 | 18.2 / 1.17 / 21.6 | **DO NOT TRADE as graded** |
| idx-intraday-squeeze-release-v3 | backtesting | 411 | +1.04, +0.51 | 12.0 / 0.71 / 31.2 | 24.8 / 1.36 / 16.5 | 22.9 / 1.40 / 23.8 | unproven (t 0.9 and 1.5 as graded); paper only |
| idx-intraday-sweep-reclaim-v3 | backtesting | 967 | +0.53, +0.16 | 18.4 / 0.97 / 21.2 | 2.3 / 0.23 / 16.9 | 27.5 / 1.73 / 21.9 | **DO NOT TRADE as graded** |
| idx-intraday-vwap-reclaim-v3 | backtesting | 1818 | +0.69, +0.38 | 22.0 / 1.05 / 22.6 | 5.2 / 0.39 / 25.3 | 25.9 / 1.57 / 17.8 | **DO NOT TRADE as graded**; with the slow trail random hours do as well |
