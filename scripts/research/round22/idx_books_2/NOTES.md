# Lab idx_books_2: notes

Run a script with `./q.sh name.py args` (goes through the queue). Outputs are in `out_*.txt`, big tables in `data/`.

## Built
- `eng.c`, `eng.py`: the round 20 reviewer's engine plus start-day phase, buy mask, veto, two bands. Returns his Vote Book to 5e-9 a day (`t0.py`) and his targets to 2e-8 (`votes.py old`).
- `prep.py old|new`: his arrays as .npy, on the old and on the repaired table of idx_dead. `nets.py`: net score from idx_dead's refitted nets. `votes.py`: voters, neural leg on all five start days.
- `flags.py`: report ranks, bond and director notices as T x N tables. `ksei.py`: company debt, warrants, share counts out of the KSEI month-end files (never read before).

## Found so far (24 December, 17:00)
- **Vote Book on the repaired table with refitted nets: 36.3% a year, Sharpe 2.30** (old 38.7%, 2.26). Neural leg on day 0 was the best of five days on the old table (36.8 to 38.7); all five days in one: 38.9% / 2.33 old, 36.3% / 2.34 new.
- **Band:** 4% gives Sharpe +0.15 old, +0.05 new. Chosen each January 2013-26: +0.09 old, +0.04 new; at double costs +0.47 and +0.22. Average of bands 1 to 5%: +0.15 and +0.09. Random refusals of the same size -0.06 and -0.04.
- **Neural Three, fast and up: dead.** Five days averaged -0.02 (old), -0.13 (new). A yearly choice takes "none" every year on the new table. But five start days in one book lift the Sharpe from 1.56 to 1.84 (old), 1.31 to 1.50 (new).
- **Bond maturities: dead.** 1,250 contract dates from KSEI, 2011 to June 2023, a period the lead did not use: flagged stocks do 3% to 21% a year BETTER than the market. On 2023-26 notices the books change by -0.09 to +0.09.
- **Growth veto: alive.** Held names in the lowest fifth on growth trail the rest of the Vote Book by 95% a year (t -2.8); no buy and sell: Vote +0.13, Neural Three +0.12, Neural Ten +0.08, Leaders +0.04; dealt to other companies -0.05, 0.00, -0.11, +0.03.
- **Bad reports as a sale (17:30): dead.** 48 forms with the liquidity at filing as a new cut; the fixed form (quarter profit under half of last year's, Rp 1.5 bn+ a day at filing, sell) +0.09 Sharpe over four families, beats 88% of the same flags dealt to other filers of the week. But a yearly choice loses (Vote -0.31, Leaders -0.14, 2022-26). The round 21 lead lives only among stocks that were liquid when they filed; small ones do the opposite (+90% a year, t 1.9).
- **Up-day clock:** +0.02 to +0.05 in every table, random waits -0.05 to 0.00. Real and tiny. Bands: +0.09 to +0.15, mostly 2011-18.
- **Industry peers' reports before one's own: dead** (54 cells, |t| under 1.6). **Share issuance, warrants, company debt from KSEI: dead** (48 cells; new debt +1.2% in 20 sessions t 3.1, but +0.2% since 2021).
- **Nets:** mean of the lab's six and idx_dead's five: Vote Book 40.0% / 2.50 against 41.4% / 2.52 (lab nets) and 36.3% / 2.34 (refitted).
- **The Vote Book trades one session after its voters** (it copies holdings at the close). Copying what they will hold after the next open: +0.07 to +0.13 Sharpe (`intent.py`). Found through `size.py`: among wanted names the third with the best 20-session return beats the worst third by 70% a year (t 6.8, all four periods).

## Attempt 4 (24 December, from 18:30)
- Read everything above. Main claim to prove: the Vote Book that copies what its voters will hold after the next open (one session sooner) with a wider band. `voters.py` (voters as functions, look-ahead check by scrambling
  the future), `sooner1.py`, `sooner2.py` (comparison, luck, costs, account size, win rate), `extras.py` (growth veto with 20 deals, no sale after a change of directors, power tilt, clocks). Outputs `out_sooner1_*.txt`.
- New data nobody used: the sharia index (ISSI) notices of idx.id, 2016 to December 2026: 22 half-yearly evaluations, files in `data/issi/z`, list `data/issi/all.tsv`; `issi_look.py` turns them into text.
- Company counts of shareholders (free-float files) start only in December 2025: too short.
- **18:50, repaired table, refitted nets (the most careful one): the sooner Vote Book holds up.** As it runs 36.3%, Sharpe 2.34, fall 18.3; band chosen each January 35.7% / 2.51 / 17.6 (t of the gap at equal risk 2.3); mean of nine
  bands from 1 to 5% 36.2% / 2.55 / 16.5 (t 3.7, better in 13 of 16 years); at double costs +0.30 and +0.29 Sharpe. The same changes dealt to other wanted names -0.47. Every session of delay costs about 0.1 Sharpe. Turnover 9.3 to 6.7.
  Future scrambled after 1 July 2024: no target before it moves. `out_sooner1_new_1_check.txt`.
- **19:00, same comparison on the three other tables:** chosen band +0.17 (lab nets), +0.25 (old table) Sharpe; mean of nine bands +0.16, +0.23; t 2.3 to 4.2; double costs +0.27 to +0.45. Consistent.
- On top of the sooner book with a 3% band (`extras.py mix`): growth veto +0.04 at the lowest fifth, -0.01 and -0.08 at 10 and 30% (20 deals to others -0.10): too small to claim. No sale for 20 sessions after a change of
  directors +0.09 (others -0.04, best of 8 +0.04), 60 sessions -1.12: thin, 2023-08 on. Tilting to bigger targets, 7 or 15% caps, neural voters every 1, 2, 3, 10 sessions: -0.16 to +0.05, nothing.
- Running: `stagger.py` (Neural Three and Ten on five start days in one account), `issi_look.py`, `extras.py new`.
- 19:15 `extras.py new`: growth veto at the lowest fifth +0.07 (beats 95% of 20 deals), +0.02 and 0.00 at 10 and 30%; double costs +0.03. No sale 20 sessions after a change of directors +0.06 (deals best +0.06). Neither is a claim.
- Next: `issi.py` (events and flags from the sharia index), report.md, returns files. Before handing in: strip the home folder path from the out_*.txt files (`grep -rl Users`).
- 19:25 `stagger.py` (five weekday versions of the neural books netted in one account, idle money earns nothing): Neural Three, old table 60.2% / 1.70 / fall 39 for the mean weekday, 59.0% / 1.98 / 34 for all five in one (t 2.0); refitted
  nets 46.5% / 1.46 / 39 (weekdays from 38 to 57%) and 46.6% / 1.69 / 31 (t 1.8). A one-weekday book of 4 or 5 names gets most of it (48.4% / 1.66 / 33). Neural Ten +0.12 to +0.19, less return. `out_stagger_*.txt`.
- `issi.py` queued: member lists exist as text from December 2019 (older notices are pictures).
- 19:35 sooner book on the mean of both net sets: 40.0% / 2.50 / fall 17.6 as it runs, 41.0% / 2.69 / 17.1 with the band chosen each January (t 2.7), nine bands 39.4% / 2.68. `issi_ff.py` (free-float ratio changes) and `final.py` queued.
- 19:45 `issi.py`: 12 evaluations. Stocks thrown out of the sharia index (324, 116 of them liquid) trail the average liquid stock by 3.9% in 20 sessions (t -3.3) and 5.6% in 60 (t -2.1); liquid ones -3.2% (t -1.4). Let in: -0.7%, liquid -3.0%.
  No buyer's edge in either direction. Being outside the list says nothing (-4% a year, t -1.1; as a veto in the sooner book -0.29 Sharpe). Rerun queued for the flags "thrown out within 60/120".
- `final.py` writes the returns files; `report.md` is next.
- 19:40 sharia index, final: thrown out 324 times: -3.8% in 20 sessions (t -3.6, down in 11 of 12 evaluations), -5.8% in 60 (t -3.0, 11 of 12) against the average traded stock; mostly small names, the book holds almost none (+0.03 Sharpe).
  A line for the do-not-hold list, not a trade. Free-float changes: nothing (t under 1).
- **NEW LEAD, closing order queue** (best bid volume less best offer volume over their sum, daily summary). On the days on disk (2020-01 to 2021-11, plus late 2026): bid-heavy third less offer-heavy third, next open to the open after +0.63%
  among liquid stocks (t 14), +0.80% among names the Vote Book wants (t 5.3), +1.54% in 5 sessions (t 3.5). The app's table has no queue for 2021-11 to 2026: `get_queue.sh` fetches it (about 1,320 days, 30 min) into `data/ss/`.
  As a clock for the book's orders on the short data: about 0 (diluted: no data in 5 of 7 years). Next: `queue2.py` on all days.
- 19:45 `final.py` done, returns files written: `returns_vote_book_sooner.csv` (repaired table, refitted nets, band chosen each January: 35.7%, Sharpe 2.51, over bills 2.17, fall 17.6) and `returns_neural_three_five_days.csv` (46.6%, 1.69, fall 31.2).
- Queue work: `queue_build.py` (grid of queue and day-average price), `queue2.py` (facts at two kinds of fill, clock, ranking), waits for `data/ss_log.txt` to say done.
- **19:55, POSSIBLE FAULT IN EVERY IDX BOOK: the open price.** `queue_build.py` (2020 to early 2024 so far): in 40 to 55% of liquid stock-days the panel's open equals the last close; where the exchange itself prints a first trade (15% of
  days) the panel's open matches it within 0.1% only 55 to 61% of the time. The queue's edge from the open is +0.57% a session (t 22) but only +0.17% (t 8) between day averages: two thirds of it sits between the panel's open and the day's average.
  To settle: is the open a real first trade? Compare with hourly bars; run the books at the day average (`queue2.py mix clock` does both fills).
- 20:00 first look at real first minutes (November 2021 to January 2023, 81 names the book wants): the panel's open copies the last close on 54% of days (truly 34%), 26% of opens are over a tick off, **but on the days the book buys the error
  is -0.01% on average**: not a flattering fill. Bid-heavy evenings gain +0.21% from the first minute to the day's average, offer-heavy ones lose 0.14%: real, small, and free for orders placed anyway. `opens.py` rerun with bad prints dropped.
- Queued next when the download is done: `queue_build.py`, `queue2.py mix facts|clock|rank|fills`, `avg.py` (both changes filled at the day's average).
- **20:05 `opens.py`, bad prints dropped (16,192 stock-days):** on days the book buys, the panel's open is fair (-0.01%); **on days it sells the panel's open is 0.40% too high** (163 sales: the first real trade is lower, the panel copies the last
  close). In that window the live rule makes 37.4% at the panel's open and 38.5% at real first minutes, the sooner book 41.0 and 38.9%. So part of the sooner gain may be this. `avg.py` settles it over 2020-26 with the day's average.
- `same.py`: sooner book 0.84 a day with the Vote Book (same bet, its replacement); Neural Three on five days 0.65 with Neural Three.
- **20:15, both changes with every fill at the day's average, 2020-26 (`avg.py`):** the sooner book keeps its gain: careful table +0.26 Sharpe (nine bands, t 3.2; at the panel's open +0.28), lab nets +0.17 (t 2.3; +0.14). All books
  lose 3 to 7 points a year against the panel's open. **Neural Three on five days does not:** -0.04 and -0.07 at the average price, and at 2020-26 opens +0.08 and 0.00 against five accounts side by side; against the mean weekday it is still
  ahead (1.54 against 1.38, 2.25 against 1.96).
- **Closing queue on all days (1,682 sessions, 2020-26):** real fact, no use. Clock for the sooner book +0.02 on average (chosen each January +0.09 at the open, -0.09 at the average); open or later by the queue -0.06 to -0.16; in the neural
  ranking -0.03 to -1.5; alone -20 to -42% a year. A high 20-day mean queue marks stocks that go on to lose (weight 0.1 costs the neural books 0.38 to 0.77 Sharpe, another stock's queue 0.07 to 0.11), but the 20-day queue by itself predicts nothing (t under 1.2 at 5, 20 and 60 sessions): closed.
- **20:20 `first.py`: the open is fine from 2025.** The exchange prints the first trade on 94% of stock-days from 2025 (equal to Kaggle's first traded minute on 96% of 3,799 checked days). On the days the books trade it is -0.07 to +0.03% from
  the panel's open, and 2025 and 2026 come out the same (Vote Book 254 and 27% against 253 and 28%). The 0.40% on sales is a fault of Yahoo's 2020-24 opens only.
- 20:25 all done: report.md, returns files, trials.csv; home paths stripped. Nothing is running.
