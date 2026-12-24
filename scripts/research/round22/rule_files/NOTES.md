# Lab rule_files: notes

- 24 Dec 17:25: started from nothing. The task said an earlier agent's work was here; the folder did not exist.
- Plan: 1. run all 41 `strategies/*.yaml` through the app's own engine (`lemma.backtest.engine.run`) on lists as they were on each date, dead names included,
  then one account per file with real costs. 2. Same with market gate, do-not-hold list, and an exit that lets winners run. 3. Yearly rolling choice. 4. New YAML, validated.
- Data: IDX daily `../idx_dead/data/panel_repaired.pkl`; IDX hourly `data/cache/IDX-*_1h_*.csv` (Dec 2024 on) and `data/cache/kaggle_ihsg/hourly` (2020 to Jan 2023),
  loaders in `../../idx_round13/w1_replay/w1_common.py`; crypto `data/cache/binance_vision/perp_1h`, `spot_1d`.
- Scripts: `base.py` (panel, app signals, walker = engine, account), `parity.py` (walker against engine), `sig.py` (signals, data/sig_*.npz: done 17:42 for all 18 daily IDX files),
  `idx_base.py` (as written, base_idx.log), `idx_grid.py` (gate x exit x strength, data/grid_*.npz), `coin.py` (4 daily crypto files), `ndx.py` (3 Nasdaq files), `hourly.py replay|design` (9 hourly files).
- Breadth and the IHSG regime are recomputed from the repaired panel (listed that day, dead ones in), not read from the app's table of today's stocks.
- Every job waits in the shared queue (about 15 waiting at 17:40), so start several at once.
- 18:31 parity: walker equals the app's engine on 3,915 trades of 60 stocks, 18 files, 0 different (again at 19:06 after a change). Nasdaq files: 343 trades, 0 different.
- **Fault of mine, fixed 18:58:** the first account judged lots and the 5% volume limit at the grown balance and let a stock enter only on its first signal day. Account numbers from before 18:58 are void
  (per-trade numbers were right). Fixed: constant Rp 100 million scale, every signal is a possible entry. Check: the Leaders rule now makes what round 19 found (was 15% a year, round 19 had 37%).
- IDX daily files as written (`base_idx.log`): 0 to 16.6% a year since 2010, Sharpe 0.03 to 1.34; all but harmonic beat random entries. Choosing gate, exit and strength each January makes them WORSE (`chain_idx.log`).
- Do-not-hold list on all 18 files, 2022 on: +2.0 points a year on average, t 1.9, better than 97% of random lists on the six best files (`idx2.log`).
- **State entry instead of trigger** (`idx2.log`, part 3): the 52-week Leaders idea in our rule language, rolling 2013-26 28.2% a year, Sharpe 1.66, worst fall 29.1. Same bet as the Leaders book (0.73).
- Crypto delisting short with real funding (`ev_delist.log`): 19.1% a year at 0.5% risk; ICT v2 to v5 lose 0.17 to 0.29R a trade on 15 coins (`ev_ict.log`).
- **New file `yaml/idx-year-high-leaders.yaml`** (idx4.py, idx5.py, final.py): state entry + strength floor 3. Rolling 2013-26, ten slots of 10%, random order, 7 single accounts 32.5 to 39.0% a year, median 34.9, Sharpe 1.70,
  worst fall 23.4; 41.1 since 2022; 28.4 without 2025. Near the high but strength under 3: 1 to 8% a year. Needs `symbols` where it fires (BRPT first) or the validator refuses it.
- **App finding:** for hourly IDX files the grader AND the paper exits (`backtest/batch.py` MODES, `forwardtest/exits.py:129`) add "sell on the first profitable close after 5 days" and "close after 15 days". The files say neither.
  Same trades: file exit +0.56R / +0.36R (2020-22 / 2025-26), with those limits +0.10R / +0.11R. Rassam's 7-day aim is the reason for them (comment in batch.py line 56).
- Hourly files with a slower trail (6 ATR of 70 bars, stop 5 ATR), chosen on 2020-22, read once on 2025-26 (`hourly2.log`): vwap-reclaim 53.7% a year, Sharpe 2.53. Checks still to do: random hours and stocks with the same exit, an hour late, double costs.
- Delisting short: holding a week instead of 3 days is not better at equal risk when chosen yearly (33.0 / 1.54 against 27.0 / 1.58). Keep the file.
- 24 Dec 20:35, **finished**. `final2.py` runs the two delivered YAML files through the app's signals (384 trades checked against the engine, 0 different); `final3.py` is the claim (ten slots, rolling: 34.9% a year, 1.70, 23.4; double costs 23.1 / 39.9; a day late 30.1).
  `returns_year_high_leaders.csv` = that chain, `returns_opening_range_v4.csv` = the delivered v4 file on both hourly periods. `finish.sh` rebuilds the table, the report and cleans the logs.
- Not done, for a later round: a `do_not_hold()` word in the rule language; Year-High Leaders with the do-not-hold list as the chosen version (37.5 against 40.2% a year since 2022, uneven by year); v4 on new hourly bars from January 2027.
