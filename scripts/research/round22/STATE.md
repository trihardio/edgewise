# Round 22 state (lead)

**Running since 2026-12-24 15:04.** Log at the end.
Lead: the tab "Round 22 strategy batch testing". Another tab can take over from this file.

## What Rassam asked (2026-12-24)
- Start only when every other Claude tab is done. As many subagents as needed, no restrictions.
- Improve everything: strategies, stock picks, coin picks, commodity picks. Extra focus on the Nasdaq.
- 99% accurate "or at the very least super duper accurate". An edge for his portfolio, green days all week. (How both are treated: `BRIEF.md`.)

## Who does what
- This tab: labs, reviews, portfolio, this file. It edits only `scripts/research/round22/`.
- Tab "Round 22 strategy batch closeout" (Rassam opened it for "the closing and the finishing part of round 22"): wiring to paper, `config/paper_books.yaml`, `tests/test_books.py`,
  grades, UI build, API reload, Strategy Tester check, round note, ledgers, dropped ideas, Decision Log, Dev Board, leftovers. It starts after one message from the lead with: where the
  results are, what is wired or written, what is half done or broken, open files.
- Commit, push and release wait for Rassam's own word.

## Start
1. Both must be true: the shared release is committed and pushed, **and** the tab "App polish and bug fixes" is done (Rassam, 2026-12-24, 14:23: "Make sure you don't start this round before the bug
   fixes and app polish is done"). A release alone is not enough: if that tab is still working after it, or stopped with an open question or unfinished edits, wait. "Round 21" finished at 14:20.
2. Run `build.py` again (it reads round 21's brief and script), copy `BRIEF.md`, `STATE.md` and `round22_labs.js` to `scripts/research/round22/` (script in `results/`), copy `same.py` and
   `index_data.py` from round 21 and extend them by the round 21 books, write a fresh `DATA.md`.
3. Check the plan limit, the charger and the network; run `caffeinate -is`. The Wi-Fi resets around 06:00: start nothing just before it.
4. Start the script twice side by side, `args: {only: [lab ids], slots: 5}`. First: paper_gap and idx_dead, because others build on them.

## Running
**Started 2026-12-24 15:04**, after release `094ed5f` and the word from "App polish and bug fixes" that it was done.
- Script: `results/round22_labs.js`, two runs, five agents each, all on the session's model (Opus 5.6).
- Run A, workflow `wf_6f5a232c-424`: paper_gap, idx_dead, nq_day, ndx_stocks_in_play, coin_books_2, picks_idx, idx_books_2, green_days, bets, wildcard.
- Run B, workflow `wf_d4c00900-971`: ndx_rotation, nasdaq_small, us_books_2, picks_coins, crypto_new, ndx_earnings, ndx_rules, picks_commodities, rule_files, sure_calls.
- Journals: folder `subagents/workflows/` of session `013d2448-6583-4e94-a018-cfa21a67c95b` under `~/.claude/projects/`.
- The script is `results/round22_labs.js`; give it the project folder as `args.root`. The run is finished and its cache went with the lead's tab, so it cannot be resumed, only run again.
- If the tab dies: each lab goes on from its folder and NOTES.md. In a new tab, start the script again with only the open labs.

## After the labs
1. Save every claim and review to `results/all_final.json`.
2. Portfolio run, modelled on `../round21/results/round21_portfolio.js`, with the reviewed survivors, then its review.
3. One message to the closeout tab (see above).

## Choices made for Rassam (asleep since about 14:25)
- 20 labs. The six Nasdaq labs are the largest group; IDX and crypto keep two or three each.
- Targets of 99% and green days every day are treated as a direction, not a bar (`BRIEF.md`).
- Time plan without a deadline from him: labs until 22:00, reviews until 01:30, portfolio until 04:00.

## Log
- 2026-12-24 15:04: started. Mac on the charger, `caffeinate -is` runs in this tab.
- 2026-12-24 15:09: LSE rows: 7.64M of 12.5M used by 15:08, about 7M by nq_day. The rest is reserved for ndx_stocks_in_play (BRIEF.md, data/cache/heavy/notice.txt; delete the notice when the round ends).
- 2026-12-24 15:14: the round 21 tab closes and handed over. New in BRIEF.md: two traps (glued simulators, downloads still running) and 1 GB a job.
  - **Portfolio base to beat:** planned 13.8 / 18.5 / 21.0% a year, bad-case fall 28 / 38 / 44%. Use `../round21/review_portfolio/returns_<account>_corrected.csv`, not the lab's own files.
    It depends on the IWM hedge, whose borrow cost lab us_books_2 measures now.
  - **Paper accounts that need the Mac awake tonight:** Crowd Clock 22:30; Pump Echo 01, 04, 06, 08 and 10; Auction Clock's order by 01:45; Taiwan publication 08:30 to 09:00 on Taiwan trading days.
  - **For the closeout tab:** changed copies of a book run beside the original on purpose, so do not merge or stop them. The Taiwan publication book is on this Mac only: never add `tw_publication*` to git and
    keep LOCAL in round21.py. One full test suite at a time across tabs (test_strategy_editor.py writes into the real strategies folder).
- 2026-12-24 15:15: the Mac runs on battery (no charger attached, 100%, about 2.5 hours). Rassam notified. `x.xml` (a list of Binance order-book files) and `run_dummy` in the project root come from this round's agents: remove them when the labs are in.
- 2026-12-24 15:16: no git from this tab until "App polish and bug fixes" writes again (it removes the Mac account name from the public history). Before the handover: list files that git would take and that still name the account (`git ls-files -o --exclude-standard scripts/research/round22`, then grep), and clean them.
- 2026-12-24 15:17: charger connected (seen at 15:16, 100%). Rassam went to sleep: "keep going with everything". A watcher reports five minutes on battery.
- 2026-12-24 15:19: public history rewritten by "App polish", main is 91a8e09; the release e4df895 is now 094ed5f; git is free again. That tab repairs us_shield.py today and makes small commits, never in this folder. Its release check names two files here with the home path (peek0.py, mirror.sh).
- 2026-12-24 16:06: "App polish and bug fixes" is finished, main is 58a0c90. Winter Shield and Snapback Shield repaired, running since 15:36. **For the closeout tab:** run `make app-check` after adding
  accounts (opens every screen, names stopped accounts); tests cannot reach the internet any more, so each new test needs its own data; next free decision number D-247 (check again before writing);
  two uncommitted note changes in Handoff.md and Dev Board.md belong to the next release.
- 2026-12-24 16:06: first report: nq_day claims the Nasdaq Day Book (lab's numbers, unreviewed): 25.3% a year, Sharpe 2.19, worst fall 10.5%, 2023-26 18.3% a year; 50% green days, 64% weeks, 74% months. Main finding: no band trades on the day after a big fall.
- 2026-12-24 16:06: `results/round22_portfolio.js` written (start it when `survivors.json` and `results/all_final.json` exist). An hourly check runs in the lead's tab at about 27 past.
- 2026-12-24 16:35: coin_books_2 is in (unreviewed): Lean All Exchanges 41.9% a year, Sharpe 2.19, worst fall 11.1%, against 45.6 / 1.68 / 17.5 for the live Big Money Lean on the same days (gain at equal risk
  t 1.9; without its ten best coins 11.2% a year); Crowd Fade is the same bet (0.75). Holding 28 days, letting winners run, funding-rule notices: no gain. Memecoin cost measured at 15 to 28 bps a side.
- 2026-12-24 16:35: idx_dead found that round 21's fault is not true as written: the table holds the dead from 2020 on, the hole is before 2020. BRIEF.md corrected.
- 2026-12-24 16:35: paper_gap so far: the stock accounts decide the same as their tests; New-venue Fade, Unlock Short and Crash Net do better as an average of many versions than with one picked a year.
- 2026-12-24 16:35: reviews start only when the last waiting lab of a run has a place, because the queue is first come, first served.
- 2026-12-24 17:35: **the plan's 5-hour limit cut all agents off at about 17:12 (reset 17:20).** The script restarted them from their notes; open labs and reviews are on attempt 2 or 3 of 9. Next window ends at
  about 22:20 and will probably be used up before that. An agent that has used all nine attempts comes back empty: start the script again for that lab only.
- 2026-12-24 17:35: paper_gap is in (unreviewed): no wrong sign, missing coin or wrong fee in any live book. Faults by money: New-venue Fade and Crash Net trade one version a year where the average of all is
  better (17.9% against 8.9%, 27.4% against 20.4%), Venue Fade sells six minutes late, Discount Snapback decides on half-old fund values, Coin Rotation counts tokenised US stocks as coins.
- 2026-12-24 17:35: idx_dead is in, no new strategy (unreviewed): on the repaired table Vote Book 36.1% a year, Neural Three 42.8, 52-week Leaders 37.4, Rescue 15.1, Trend State 16.8, Nine Books with the list 46.7;
  without the two best years 23.8 / 26.1 / 20.0 / 6.5 / 10.0 / 26.4.
- 2026-12-24 17:35: ndx_rotation is in (unreviewed): Strongest Few 36.6% a year against 18.0% for QQQ and 25.8% for QQQ at the same swings; worst fall 40%; no edge without Nvidia, Tesla and Micron.
- 2026-12-24 17:35: picks_coins is in (unreviewed): the Screener's coin rows lose (-0.05R on 32,870 replayed rows, score does not sort them); a ranking by flow, funding and open interest as pairs 35.4% a year, Sharpe 1.50.
- 2026-12-24 17:35: crypto_new has a first claim (unreviewed, report unfinished): Gate Crowd Book 42.1% a year, Sharpe 2.10, history only since October 2023.
- 2026-12-24 18:11: sure_calls' s5_us.py (2.9 to 3.1 GB) held both places since 17:38; 7 of 9 parts done, so left to finish (about 18:17). 21 jobs wait. All labs told to split jobs over 1 GB.
- 2026-12-24 18:35: **review of nq_day: Nasdaq Day Book HOLDS**, rebuilt blind from the rule: 25.4% a year, Sharpe 2.18, worst fall 10.0% (2020 to 22 December 2026); 2023-26 18.0%, 1.89. With orders one minute
  late and double costs 20.2%, 2023-26 14.5%. Plan on 14 to 18. Needs about 50,000 dollars or more in whole micro contracts. **For wiring:** judge fills at 16:01 and 09:36; it needs a live five-minute NQ and ES feed (not checked);
  returns in `review_nq_day/returns_nasdaq_day_book.csv`.
- 2026-12-24 18:35: sure_calls so far (unreviewed): a 99% floor ("will not close below x") over 1 to 20 sessions was right 98.2 to 99.2% of the time on indexes, gold, oil, bitcoin and IDX stocks; direction stays silent
  even at 80%; selling options at that floor loses money or earns under 1% a year.
- 2026-12-24 18:35: waiting for one of the ten places, not stuck: bets, crypto_new, green_days, picks_idx, us_books_2, ndx_rules, nasdaq_small, review of ndx_rotation.
- 2026-12-24 18:35: **ndx_stocks_in_play found that Yahoo's open of US stocks is the first trade, not the auction** (its own 47% a year claim rests on it and is being retested at real auction prices). It may also
  flatter Filing Drift, first auction (round 21, on paper) and Insider Scorecard: to be settled before the handover. In BRIEF.md and the notice.
- 2026-12-24 19:35: **review of coin_books_2: all three HOLD, one bet in three versions.** Lean All Exchanges 41.8% a year, Sharpe 2.27, worst fall 11.4%; both lean accounts in one 59.0 / 2.65 / 13.0 (moonshot);
  Crowd Fade 41.4 / 1.77 / 16.7 (moonshot). Without the ten best coins 9.5, 15.0 and 13.4% a year. The gain over the live Big Money Lean is not proven. The lab's panel lacked 21 coins; the reviewer's figures have them.
- 2026-12-24 19:35: **review of paper_gap: both HOLD.** Venue Fade as the average of 128 versions, sold at 00:01 UTC: 16.9% a year, Sharpe 1.54, worst fall 9.4% (3 to 5% a year in 2022-24, 41 and 37% since). Crash Net as
  the average of 384: 28.8%, 2.65, 4.9%, but 6.5% a year since January 2025, and **inside 10 October 2025 the account stood 53% down with 98% invested**: never lever it, do not size it by the 4.9%.
- 2026-12-24 19:35: **review of picks_coins: Coin Pick Book HOLDS.** Rebuilt 39.5% a year, Sharpe 1.63, worst fall 18.1%; keep the lab's lower 35.4 / 1.50 / 22.4. **For wiring:** trade the difference in units, never close and
  reopen a coin: paying both costs each time leaves 26.5%, and nothing at double costs. Green 53% of days, 60% of weeks, 75% of months.
- 2026-12-24 20:35: **review of ndx_rotation: Strongest Few HOLDS, as a moonshot.** Corrected 36.3% a year, Sharpe 1.02, worst fall 40% (QQQ 18.0%, at the same swings 26.7%). Three stocks and three quarters made the whole lead. **For wiring:** guard
  against re-used tickers (SPCX was two securities): no ranking before 126 sessions of the same company. Corrected returns in `review_ndx_rotation/returns_strongest_few_corrected.csv`.
- 2026-12-24 20:35: sure_calls is in (unreviewed): near-certain on how far, not on which way. 99% floors over 20 sessions right 98.8 to 99.2% (S&P, IHSG, IDX stocks, large US stocks); best direction call 62% over a week. Survivor After a Scare
  (short UVXY after a scare), moonshot. `sure.py` answers None where the promise did not hold: for the app.
- 2026-12-24 20:35: picks_idx is in (unreviewed): the app's first three liquid IDX picks rose 43.5% of the time and made 0.9% in 20 sessions; the new ranking 53% and 4.0% (difference 3.1 points, t 4.1). In the last month the new one lost more.
  Fault: the journal in the app looks better than it is (`learn._walk` buys at the close of the signal bar and charges nothing).
- 2026-12-24 20:35: idx_books_2 is in (unreviewed): the Vote Book copies its voters one session late; one session sooner with a wider band: Sharpe 2.51 against 2.34, return about the same (35.7 against 36.3% a year). In place of the Vote Book, not beside it.
- 2026-12-24 20:35: picks_commodities is in (unreviewed): Commodity Mix 5.2% a year over cash, Sharpe 0.73, worst fall 19.8%; China Commodity Ranks 4.6%, 0.80, 9.9% (moonshot); single picks right about 55 of 100 after 60 days.
- 2026-12-24 20:35: wildcard is in (unreviewed): no new book. Weekend Snapback should sell on Monday 01:00 to 04:00 UTC: Sharpe 2.39 against 1.79; a later entry falls less (2.0 against 7.5%). 39 to 40 weekends only.
- 2026-12-24 22:35: the plan limit stopped everyone from about 21:05 to 22:30. Open labs on attempt 6 of 9. Review verdicts are what counts below; the rest is the labs' own figures.
- 2026-12-24 22:35: **review of picks_idx: New Three HOLDS as an order for the picks**: 53% up, +4.1% in 20 sessions, against 43% and +0.8% for the app's first three (gain 3.4 points, t 4.4). Honest chance per grade: A 53% up, B 51, C 44, D 39, F 35.
  As an account 16.4% a year, Sharpe 1.83, worst fall 19.8% (repaired; without 2025 10.7%). **Fault to avoid when wiring:** count shares in adjusted units (price scale changes on 2 January 2020 and at every split).
- 2026-12-24 22:35: ndx_stocks_in_play is in (unreviewed): Opening Auction Pairs, Nasdaq stocks bought and shorted in the opening auction, out at the close: 41.0% a year, Sharpe 1.75, worst fall 29%; 16.4% at double costs. At true auction prices on
  150 random days +14.4 bps a day (t 1.5). Fault confirmed: Yahoo's open flatters a pick by 3.9 bps, 6.7 bps when also sold at the open.
- 2026-12-24 22:35: nasdaq_small is in (unreviewed): Overlooked Results (small US company, good report before the open, bought at the next close): 17.9% a year, worst fall 40%; hedged 14.2%, Sharpe 1.43, 15%. 52% of trades win. Plus a do-not-hold list.
- 2026-12-24 22:35: rule_files is in (unreviewed): none of the 41 rule files is worth real attention on its own; every ICT file loses every year; crypto trend profit is 2020-21 only. New files IDX Year-High Leaders (34.9% a year, the same bet
  as 52-week Leaders) and IDX Opening Range Break v4 (long shot, needs an app change).
- 2026-12-24 23:35: 17 of 20 labs in, 27 claims, 18 with a verdict: 15 HOLD, 3 WEAKER, none BROKEN. Open labs: bets (report there, last work), us_books_2, crypto_new. Claims waiting: ndx_stocks_in_play 2, sure_calls 1, rule_files 2, nasdaq_small 1, ndx_earnings 1, ndx_rules 2.
- 2026-12-24 23:35: **review of green_days: greenest WEAKER, balanced and richest HOLD.** Rebuilt at normal costs: 21.6 / 28.4 / 39.9% a year, worst fall 4.4 / 6.1 / 8.3%, green days 60 / 59 / 59%, weeks 75 / 72 / 73%, months 88%. After the luck cut plan on
  7 / 8 / 10% a year, 50% of days, 58% of weeks, 67% of months. About a dozen of its books have no paper account. December 2026, the only unseen stretch, was slightly red.
- 2026-12-24 23:35: **review of idx_books_2:** Vote Book one session sooner HOLDS as a safer version, not a richer one (35.0% a year, Sharpe 2.46, worst fall 16.9%). Neural Three on five weekdays WEAKER (42.6 / 1.58 / 32.6).
- 2026-12-24 23:35: **review of picks_commodities: both HOLD.** Commodity Mix 5.35% over cash, 0.74, 22.0%, but judge a 100,000 dollar account against 3% and 0.4. China Commodity Ranks 5.05 / 0.89 / 9.9 (moonshot).
- 2026-12-24 23:35: **review of wildcard:** Weekend Snapback sold when the shares are back WEAKER (52% on a yearly scale from nine months, Sharpe 2.52, worst fall 7.1%); late entry HOLDS (30.5 / 3.45 / 2.8). EXITS is the only constant to change in
  `weekend_snapback.py`; `tests/test_weekend_snapback.py` line 93 names the old hours.
- 2026-12-24 23:35: unreviewed: ndx_earnings Echo Book (names linked to companies that reported overnight, stands or falls with the opening auction); ndx_rules two small moonshots (2.55% a year over bills); bets TruEV Early Bird (Kalshi index of
  battery metals, +11.4 cents a bet, 802 bets, t 6.8, small in dollars); us_books_2 Filing Drift on fresh news only 33.0% a year, hedged 30.9%, Sharpe 2.51, worst fall 7%, against 25.5 / 2.10 / 9 as it runs.
- 2026-12-24 23:35: `verdicts.py` (a temporary script, not kept) printed every verdict from the workflow journals and wrote `results/all_final.json` when all are in.
- 2026-12-25 00:29: **all 20 labs are in** (33 claims, 54,390 versions); run A is complete. 32 claims have a verdict; open: review of ndx_earnings (Echo Book). Reviewers' own numbers:
  - ndx_stocks_in_play: Opening Auction Pairs WEAKER 24.6% a year, Sharpe 1.29, fall 21% (double costs 6.1%); Overnight Auction Pairs WEAKER 36.6 / 1.54 / 29 (double costs 6.2%). Since 2022 Sharpe 0.81 and 0.58.
  - us_books_2: Filing Drift, fresh news only, hedged HOLDS 29.9 / 2.47 / 8; Report Day HOLDS 12.4 / 1.71 / 17; Report Week HOLDS 11.0 / 1.69 / 13; Insider Scorecard bought in the evening WEAKER 14.7 / 0.85 / 21.
  - crypto_new: Gate Crowd Book HOLDS 34.7 / 1.80 / 11.8 (2024 -9%, plan on 10 to 18). bets: TruEV Early Bird HOLDS at quoted prices, the size is not proven (about 377 dollars on 1,000 in seven months).
  - rule_files: IDX Year-High Leaders WEAKER 27.9 / 1.65 / 26.0 (clean chain 23.5); IDX Opening Range Break v4 HOLDS as a moonshot 42.3 / 2.12 / 15.3. nasdaq_small: Overlooked Results, hedged, WEAKER 10.8 / 1.32 / 10.
  - sure_calls: After a Scare HOLDS 3.4 / 0.85 / 4.8 (bills alone 1.4; 10 scares). ndx_rules: Notice Night WEAKER 4.2 / 0.43 / 5.5, Thrown Out WEAKER 21.0 / 0.80 / 42.5.
- 2026-12-25 00:29: **new fault, from the review of nasdaq_small:** the US small-company price table holds almost no company that died before 2024 at a daily price (they come from SEC prints on under half of the days). Dead ones cost Overlooked Results
  3.4 points a year. Filing Drift and Insider Scorecard, on paper, use the same table: to be checked in the portfolio run.
- 2026-12-25 00:30: agent started on `review_us_dead/`: Filing Drift (as on paper, and fresh only) and Insider Scorecard with the dead companies put back. The portfolio run waits for it and for the review of ndx_earnings.
- 2026-12-25 00:35: **every lab and every review is in: 33 claims, 24 HOLD, 9 WEAKER, none BROKEN; 54,390 versions.** `results/all_final.json` and `survivors.json` written. Review of ndx_earnings: Echo Book HOLDS 13.1% a year,
  Sharpe 2.08, worst fall 6.2% at the first trade of 09:30; plan with 10.5%; the real auction price of its names is not checked.
- 2026-12-25 00:35: portfolio run started (`results/round22_portfolio.js`), then its review.
- 2026-12-25 00:36: `HANDOVER.md` written: repairs, what goes on paper first, what the app should show, what stays off. Lead's choice, not Rassam's. Notice file deleted. fetch6.py (a leftover download of ndx_stocks_in_play) stopped.
- 2026-12-25 01:18: **closeout tab found that the reviewed Venue Fade series is refilled nightly.** In one account: 15.0% a year, Sharpe 1.55, worst fall 9.5% (not 16.9 / 1.54 / 9.4). In BRIEF.md and the notice for the portfolio. Agent on `review_refill/` checks the other averaged series.
- 2026-12-25 01:19: `returns_venue_fade_one_account.csv` is there (closeout tab). Crash Net on paper is the 12-version form (builder: 27.9 / 2.66 / 5.6); Coin Pick Book replayed for 2026 through its live code as one account: +51.9% against the lab's +49.1%.
- 2026-12-25 01:30: **review_refill is done: Venue Fade was the exception.** In one account Crash Net on paper 27.8 / 2.66 / 5.6, Coin Pick Book 37.3 / 1.56 / 21.7 for the full record, Filing Drift hedged 25.7 / 2.15 / 8.6, all others within
  2.5 points a year. Big Money Lean pays 1.7 points a year for its daily resize; leaving differences under 0.1% of the account alone wins it back. TruEV's file must not be compounded: 1,000 dollars became 2,157 in seven months.
  The round 21 portfolio simulator evens books out daily for free (moonshot 80.5 instead of 81.3 when paid monthly).
- 2026-12-25 01:40: **review_us_dead is done: Filing Drift was flattered by about 4 points a year** (likely, not proven: t -1.3 to -1.9). With the dead companies in: as on paper hedged 21.8% a year, Sharpe 2.09, worst fall 9% (was 26.2);
  fresh news only, hedged 25.7 / 2.45 / 8 (was 29.9), true share 23.7, harsh bound 22.8. The gain of fresh over paper survives (+3.1 points, t 2.1). Insider Scorecard 9.8 / 0.59 / 41 over 2013-26 (was 10.7), -10.2% at double costs;
  evening 11.0 (was 14.7). Plan: 22 / 24 / at most 10 / 11. At the refit of 31 March 2027 train Filing Drift on the repaired table without `m_turn` (`review_us_dead/build.py`, `fit.py`).
- 2026-12-25 01:40: Mac on battery since about 01:29 (100%, about 2 h 45 min at 01:35); Rassam notified on the desktop.
- 2026-12-25 02:02: **portfolio lab is in (review running, so not yet checked):** plan 13 / 18 / 20% a year (steady, aggressive, moonshot), bad-case fall 25 / 35 / 39%. Round 21's six books in this round's stricter simulators plan
  12.7 / 17.1 / 19.5, not 13.8 / 18.5 / 21.0; the changes add 0.4 and 0.6 points, about the size of the noise. In: Filing Drift on fresh news, both lean accounts in one, Vote Book sooner, Neural Three on five weekdays. Best new idea
  for later: Nasdaq Day Book (bad-case fall 31 instead of 35% at the same plan), but it needs an account of about 310,000 dollars. Round 21's moonshot could not have been held: 1.5x at the US broker breaks margin rules on 17% of days.
  Expect 53 to 54% green days, 59 to 60% green weeks, 67% green months, and a red run of 8 or 9 days in three years.
- 2026-12-25 02:02: the closeout tab has the ten accounts live since 02:00 (68 in all, no error) and commits the whole tree on Rassam's word ("save all and release", typed in that tab). This tab commits nothing.
- **Open for whoever takes over:** `portfolio/review.md`. When it is there: correct "The books together, as one account" in the round note if a number changes, then the round is closed.
- 2026-12-25 02:10: **portfolio reviewed: it rebuilds exactly and the plan is fair.** Corrected plan 13.0 / 17.6 / 19.5% a year, bad-case fall 25 / 35 / 39%, chance of losing half under 0.1 / 0.3 / 0.7%; green days 53%, weeks 58 to 59%,
  months 65 to 66%. Flow Book carries it: cut as hard as the others, 11.7 / 14.9 / 16.3. Round note corrected. **Round 22 is closed for this tab.** Released before that as 17f5601c (D-247); this file, the round note and four review files came after it.
- 2026-12-25 03:30: the lead's tab is closed on Rassam's word. Those later files went out with D-248 (`3ab3a501`). No job or agent of this round is running.
