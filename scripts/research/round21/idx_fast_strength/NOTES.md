# idx_fast_strength: notes
- Base: Vote Book targets with the R/r file fault repaired (`round20/review_idx_improve/labfix/data/W_1gfix.npy`): 40.6% a year, fall 17.8%, 2011-26. `fs.py` = loader, `fills.py` = own fill prices.
- a1: fact holds. Top fifth by 20 sessions, best state fifth: +1.70% a week (t 4.7), pool +0.83%. Names the Vote Book wants and fast: +2.30%, wanted and not fast +0.94%.
  Day shape 2020-26 (fast, best state): +0.43% overnight, +0.41% open to day average, -0.38% average to close.
- b1: tilting the Vote Book's targets to fast names: no gain (same-risk 36% to 41% against 40.6%).
- b2: fast strength as clock: buys that wait for an up day +0.08 Sharpe, for rank above .8 +0.05; waiting for a dip costs 3 to 8 points a year; holding sales back adds fall, no return.
- b3: moving the fills (open, average, close, even the same-day close as an upper bound) is worth at most 1 to 2 points. Dead.
- c1: stand-alone book on fast strength, 448 versions (running).
- b4: buys that wait for an up day (max 5 sessions): Sharpe over bills +0.074, 60 random waits mean -0.034, sd 0.029, best +0.033. Up day and rank>.8, max 10: +0.11. Real but about 1.5 points a year at equal risk.
- c1: stand-alone fast book, 640 versions, trail exit best; rolling best-1 42.3% (2013-26), Sharpe 1.76, corr 0.54 with the Vote Book. Next c2: fast voters like the Vote Book's, and as third family.
- c2: 2,592 fast voters, best 40 each January vote on one account ("fast vote book"): 37.3% a year, Sharpe 1.98, fall 19.6%, corr 0.69 with the Vote Book; 25.9% at 2x costs. Joined 75/25 with the Vote Book in one account: 42.4%, Sharpe 2.45 (2.31 alone), fall 18.1%.
- c3: 75/25 plus the up-day clock 42.6%, Sharpe 2.53, fall 17.8%. Random names from the same lists: alone 28.8% (best of 12 33.8%), joined Sharpe over bills 2.02 (best 2.09) against 2.16. Fast names in idle money only: worse than the Vote Book alone.
- c4: fills. Next: a2 (what separates good from bad fast names), then rolling choice of mix and clock.
- FAULT I CAUSED: c4.py imported round 20's c2.py by name clash; that script re-saved five arrays in round20/idx_improve/data (W_vote, W_L_voters_only, W_N_voters_only, W_plain_L_only_no_overlay, W_plain_N_only_no_overlay) using repaired prices.
  Exact originals rebuilt in `data/r20_regen/` (regen.py; its printout equals round 20's out/c2.txt). Not copied back: that folder is read-only for labs. Path order fixed in fs.py.
- a2: inside the fast list, names with rising value per trade (20 against 100 sessions) did +4.7% better over 20 sessions (t 1.9, 2020-26 only), yearly strength +2.7% (t 2.1), last 5 sessions +0.8% in 5 (t 2.5). Overnight share, sector, tick size: nothing.
- c4: fast vote book fills: moment of day worth under 1 point; 46.4% at zero ticks, 41.9% half a tick, 37.3% one tick. 1,935 trades on 910 days, win 31%.
- d1: rolling choice (share of fast book 0 to 50%, four buy clocks) 2013-26: best-1 40.9%, Sharpe 2.46; all 20 versions averaged, no choice: 41.3%, Sharpe 2.50, fall 17.7%, against the Vote Book's 38.1%, 2.22, 17.8%. At 2x costs 31.3%, 1.98. Better in all four periods. SURVIVOR candidate "Vote Book Plus" (data/W_all20.npy, from 2013). Next e1: luck, block bootstrap, skips, Leaders with the clock; then final.py and the report.
- e1/g1: inside single rules the up-day clock hurts Leaders (Sharpe -0.08) and does nothing for Neural Rank; Neural Three with "fast and up" 57.5% against 45.1% on the lab's own weekday, but averaged over five weekdays and two scores the gain is -0.02 to +0.16 Sharpe. Not claimed.
- final: Vote Book Plus 2011-26: 42.7% a year, Sharpe 2.55, fall 17.7% (Vote Book 40.6%, 2.31, 17.8%); 2x costs 32.7% against 29.1%. Block draws: Sharpe gain +0.22, 5% to 95% +0.07 to +0.37.
  Sharpe over bills: Vote Book 2.03, clocks only 2.12, fast only 2.16, both 2.25; random names from the fast lists 2.10 (best of 12 2.15); fast lists ranked by YEARLY strength 2.22, so the 20-session ranking itself is not the source.
- h1 (next): is the third family just more Leaders? Control family = same grid on yearly strength; cut-data check; wide bands; targets today.
- DONE: report.md, returns_vote_book_plus.csv, returns_fast_vote_book.csv (the leg, not a survivor), trials.csv.
