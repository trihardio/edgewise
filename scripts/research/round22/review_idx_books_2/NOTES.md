# Review of idx_books_2: notes
- 24 Dec 2026 22:40. The task said an earlier attempt left work in this folder. The folder did not exist, so everything here is from this attempt.
- Order of work: own rebuild (vb.c, vb.py) from the claim text before opening the lab's code; then compare; then break tests; then report.md.
- Prices: round20/review_idx_improve/data/panel.npz (built from raw files by round 20's reviewer, not by this lab) and the same table with the
  names that died before 2020 (round22/idx_dead/data/mirror/new). Indicators: round 20 reviewer's core.load().
- r1.py rev lab (round 20 reviewer's table, round 19 lab's nets, own engine): Vote Book sooner 35.8% / Sharpe 2.49 / fall 17.6 (claim 35.7 / 2.51 / 17.6); old book in the same engine 38.6 / 2.26 / 20.7.
  Neural Three x5 netted 58.8 / 1.99 / 33.9 (claim 46.6 / 1.69 / 31.2): the lab must use other nets; next: nets p,q,r,s,u and the repaired table. Output: data/r1_*.txt
- All four tables/nets done before opening the lab's code (24 Dec 23:00). Vote Book sooner: 33.8 to 40.7% a year, Sharpe 2.44 to 2.67, fall 16.7 to 18.5; old book, same engine: 36.7 to 39.6, 2.26 to 2.41, 17.5 to 21.4.
  "Sooner" alone (same five days, same 1% band): Sharpe +0.09 to +0.10. Neural Three x5: 48.0 to 58.8%, Sharpe 1.72 to 1.99, fall 34 to 38.
- 23:10 The net files inside idx_dead's mirror (net_p..u.npy) are the OLD ones; the refitted ones are pred_*.npy in round19/review_ml_idx/data of the mirror. nets.py maps them (equal to the lab's net.npy to 5e-7).
- r1.py new new_refit = the lab's own table and nets, my engine: Vote Book sooner 35.0 / 2.46 / 16.9 (claim 35.7 / 2.51 / 17.6), old live book 36.0 / 2.30 / 17.6;
  Neural Three x5 45.9 / 1.68 / 31.5 (claim 46.6 / 1.69 / 31.2). Both claims rebuild.
- Lab code read after that. Differences to mine: voters picked per start day (mine on the mean of the five), planned buys not limited by cash (mine are), year switch one session later. No fault found in the reading.
- Next: r2.py = break tests (fills at day average / next close incl. 2011-19 where Yahoo opens copy the last close, 2x costs, lag, luck, names, bars, seeds, compounding).
- r2.py fills (data/fills_new.txt), careful table, new v old live book: open +0.16 Sharpe (t 1.9), day average all years +0.20 (t 2.5), next close +0.21 (t 2.3). Return at the average price 33.2 v 33.5, at the next close 33.0 v 33.5.
  By period the gain is +0.2 in 2011-14, 0 to +0.4 in 2015-19, 0 to +0.1 in 2020-24, +0.3 to +0.5 in 2025-26. In 2011-12 Yahoo's open is the day's close on 98-99% of stock-days, so those years already fill at the close.
- r2.py stress and cost2 done (data/stress_new.txt, cost2_new.txt): one session late 33.0/2.29; Rp 1bn 36.2; idle earns nothing 32.5; without its best 10 names 25.1, best 20 17.9; only names over Rp 3bn a day 22.2/1.96; no held name moved over 36% in a day;
  beta 0.30; without 2025 27.6 (without 2021 and 2025 24.1). 2x costs 27.2/1.99 against old 26.3/1.76 (t 2.5). Daily correlation with the lab's file 0.978.
- Next: r3.py (Neural Three: fills, seeds, costs, more names; luck draws for both; future scrambled).
- r3.py three (data/r3_three.txt): five in one 45.9/1.68/31.5; mean weekday 46.4/1.45/39 (38 to 57); gain +0.22 (t 1.8) at the open, +0.14 (t 1.1) at the day's average (41.6/1.56) and at the next close (42.2/1.58); 2x costs 30.5/1.22 v 31.2/1.07;
  against five accounts side by side +0.01, -0.06 at the average: netting adds nothing beyond spreading. One weekday with 4 names 48.4/1.66/33. Without best 10 names 21.8. Daily correlation with the lab's file 0.999.
- r3.py ahead: everything after 2 May 2023 scrambled, no target before it moved (tests voters, choice and account, not the nets' training: that was checked in round 19).
- r3.py seeds (data/r3_seeds.txt): five single net sets: Vote Book sooner 34.1 to 36.0 / 2.42 to 2.55 (old 35.7 to 37.8 / 2.29 to 2.36); Neural Three five in one 40.5 to 45.3 / 1.55 to 1.66, gain +0.19 to +0.24 (t 1.4 to 1.8).
- r3.py luck (after fixing two faults of my own check): random names from the rules' own lists 24.7% / 1.55, best of 8 27.7 / 1.69; Neural Three from random names of the strongest fifth 4.3%, best 10.6.
- bars.py: nine biggest winners, 2025-26: table returns and opens equal the exchange's file (differences are dividends).
- Now: r4.py = repaired numbers with Yahoo's 2013-24 opens replaced by the day's average (voters too), and the 1% band against the wide one. Then report.md.
- r4.py (data/r4.txt), Yahoo's 2013-24 opens replaced by the day's average: Vote Book sooner 32.1/2.34/17.9, with the 1% band 34.7/2.31/16.9, old 34.0/2.20/17.6 (gain +0.13, t 1.5; 2x costs +0.27, t 3.1);
  Neural Three five in one 42.6/1.58/32.6 v mean weekday 44.5/1.42/39. Files returns_repaired_*.csv. Checking now (opens.py) whether those opens are really wrong.
- opens.py: 14,686 liquid stock-days of 2020-21 where the exchange file has an open: Yahoo's equals it on all of them (never over a tick off). So Yahoo copies the exchange's OpenPrice field. The share of opens equal to the last close
  is the same in 2025-26 (exchange opens), so that share proves nothing. Whether OpenPrice was a price one could have had: minutes.py (Kaggle minute bars, Nov 2021 to Jan 2023) on the days the two books trade.
- minutes.py: Vote Book buys -0.02%, sales -0.25% (t -2.0) against the table's open; Neural Three buys +0.20% (t 1.7), sales -0.26% (t -2.3).
- DONE. Verdicts: Vote Book sooner HOLDS (35.0/2.46/16.9; careful fills 32.1), Neural Three on five weekdays WEAKER (42.6/1.58/32.6). report.md written, nothing running.
