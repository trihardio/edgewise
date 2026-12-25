# Notes: lab all_versions (round 23)

- 08:25 started. Plan: one simulator a book, positions of all versions summed, against the yearly pick on the same days.
- 08:33 `common.py` (figures), `auction.py`, `crowd.py`, `calm.py`, `carry.py` run (logs in data/*.log). a year / Sharpe / worst fall, one account:
  Auction Clock live (20 best) 10.0/0.87/16.8, all 216 9.0/0.93/11.6, scaled to the same swings 10.4/0.90/14.2: small gain. One instrument, so the number of versions costs nothing.
  Crowd Clock live (115 best) 16.5/1.11/25.2, all 1,152 15.4/1.08/21.3: no gain. Keep.
  Calm in Bulls live (5 best) 10.6/0.92/16.1; all 120 0.2 (most gates are bad); all 24 with the bull gate 15.1/1.17/10.9. TO DO: choose the gate by a rolling rule, not by its name.
  Small Coin Carry live 15.9/5.2/5.6; 6 versions (7/14/30 days x 10/20 slots, hold 20) 17.0/7.1/3.9, 2x 13.9 against 12.6; all 72 in data/carry.log.
- 08:45 more books (one account, a year / Sharpe / worst fall; live pick then averages):
  Quarter Opener (`quarter.py`): live 16.4/0.99/16.9, six versions of the first part 18.0/1.24/22.8 (t 0.3) in 2021-26 but 5.4 against 8.1 in 2010-20 (t -2.0); all 24 lose. Keep the pick.
  Taiwan Sales (`taiwan.py`): main board live 25.8/1.01, all 27 18.4 (t -3.4), nine with the mix score 23.4; TPEx live 29.1/1.00, all 27 24.2, nine mix 29.7. Keep the pick.
  Unlock Short (`unlock.py`): live 8.1/0.65/14.9, all 80 16.2/1.20/12.8 (t 1.4), four horizons at a 20% jump 15.1/1.36/10.1. Candidate.
  Flow Machine (`flow.py`): live 31.9/1.87/14.7, all four layers 31.6/1.86/12.4, the two with the trend book 35.7/2.02/12.2 (t 2.5; chosen by eye, TO DO best 2 each January).
  Miner All (`miner.py`): live 21.9/1.40/13.6 (2x 12.5), all 14 settings 24.3/1.52 (2x 13.2), three bands at 5-day smoothing 24.1/1.51 (2x 14.9). Candidate.
- 08:45 `refit_train.py` running: 12 refits a year of the four learned IDX scores -> data/refit_<Y>.npz. Next: `refit_judge.py` on picks and on the New Three account.
- 08:58 follow-ups: Flow Machine best 2 layers each January (same past Sharpe as the pick) 35.7/2.02/12.2 against 31.9/1.87/14.7, t 2.5, 2x 28.7 against 25.2: SURVIVOR (`flow2.py`).
  Unlock Short five horizons at a 20% jump 15.1/1.36/10.1, 2x 13.7, against 8.1/0.65/14.9 (t 1.3); shorts dealt to other coins 1.8 a year, best of 100 13.6; 74 episodes: SURVIVOR, thin (`unlock2.py`).
  Miner All: best 3/5/7 each January no gain; three bands 24.1, 2x 14.9 against 21.9, 12.5; a day late 20.3 against 17.7 (`miner2.py`).
  Calm in Bulls, gate chosen each January then all its versions 12.0/0.93 against 10.6/0.92 (`calm2.py`): no proven gain; the 15.1 of the bull gate knows the answer. `calm3.py`: pick against average inside the bull gate.
- 09:25 `skill.py` (data/skill.csv): does January see next year's good versions? Rank correlation past to next year: Quarter Opener +0.34 (t 3.7), Taiwan on publication day +0.37 (t 3.1), Taiwan Sales +0.21/+0.14, Calm (all gates) +0.32: keep picking there.
  Miner -0.19, Calm inside the bull gate -0.17, Unlock -0.04, Crowd +0.07, Auction +0.11, Carry +0.16: no skill, averaging loses nothing. Flow Machine +0.44, but only between "with" and "without" the trend book.
  Unlock Short: the version held now, fixed, made 15.8/1.41, so five horizons (15.1) gain nothing against today's version, only against switching each January.
- 09:40 refits judged (`refit_judge.py`): 12 refits +3.98% a pick against +3.93 for two, no gain, only steadier names (6 refits 87%, 2 refits 80%). report.md written. DONE: claims Flow Machine two layers, Carry best 5, Miner All three bands.
- 09:50 Beyond the mission: `lean.py`, Big Money Lean (in the main accounts): all 243 follow versions, no pick, 55.9/1.97/16.5, 2x 47.5 against best 20 54.4/1.89/20.6, 2x 42.0. Averaging nets trades. NEXT: with the do-not-hold list, both leans in one, adds.py.
- 10:10 Lean in round 22 simulator: all 243 52.3/1.86/18.7 against 20 picked 54.2/1.74/24.0; both leans in one 59.0 against 69.2 (t -1.6): keep the pick (`lean2.py`, `lean3.py`). Carry best five a day late 17.5 against 15.8. FINISHED.
