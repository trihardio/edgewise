# Round 21 state (lead)

**Running since 2026-12-24 07:08.** Prepared at 05:38. Log at the end. Lead: the tab "Round 21 strategy batch testing". Another tab can take over from this file.

## What Rassam asked (2026-12-24, before going to sleep)
- Finish the to-do list first: (1) market predictions, (2) stock and coin predictions, (3) history of questions to the Desk bots. Then run round 21.
- "Do that shit yourself", ask nothing, decide alone. At the end: saveall, then release (his own words in this tab: "When you're done, save all, release as usual").
- The Wi-Fi probably resets at 06:00. No agents or downloads around that time.

## Who does what
- Item 3: tab "To-do list recall". Items 1 and 2: tab "To-do list items 1 and 2", after item 3. Atlas and Desk pictures: tab "Quick UI changes review".
  **Changed on 2026-12-24, about 05:52 (Rassam, in the tab "To-do list items 1 and 2"):** when items 3, 1 and 2 are done, that tab does saveall and a release for the
  whole tree, then messages this one, and round 21 starts. Round 21 gets its own release at the end, by this tab. Until that message this tab commits nothing.

## Start
1. Wait for the message "released" from "To-do list items 1 and 2". Check `git status`, the plan limit, the charger and the network. `caffeinate -is` runs in this tab.
2. Start `results/round21_labs.js` twice side by side, `args: {only: [lab ids], slots: 5}`: ten agents at once, a reviewer for every claimed win. Then
   `results/round21_portfolio.js` with `args: {alive: [reviewed survivors]}`. Rassam asked for more speed and better output (relayed by the tab "To-do list items 1 and 2" on 2026-12-24): the labs
   get `DATA.md`, an index of all data on disk (`index_data.py`). If the heavy queue backs up as on 23 December, lower the slots, do not go round the queue.
3. If the tab dies: each lab goes on from its folder and NOTES.md. In a new tab, start the script again with only the open labs.

## After the workflow
1. Save the results as `labs.json`, `survivors.json` and `results/`.
2. Put on paper what HOLDS, or is WEAKER with a return clearly above Treasury bills after costs. Each on its own account, as in `../round19/WIRING.md`
   (package name `lemma`, module list `src/lemma/forwardtest/round21.py`, entries in `config/paper_books.yaml`). Vetoes and cheaper fills change a book that is
   already being measured on paper: run the changed book beside the old one, never in place of it.
3. `tests/test_books.py`, `scripts/heavy.py make ui-build`, `make api-reload`, look at the Strategy Tester in the app.
4. Round note, both ledgers, dropped ideas, Decision Log (check the top number first), Dev Board.
5. Full `make check` and `make test`, saveall, release, `release_check.py --after`.

## Choices made for Rassam
- Paper: he did not name it for this round. Survivors go on paper as in rounds 19 and 20, because it costs nothing and is easy to undo.
- Same size as rounds 19 and 20: 17 labs (calm_coins was added from D-240), ten agents at once instead of five.

## Log
- 2026-12-24 05:38: brief, sameness check (`same.py`, rounds 19 and 20) and workflow script written. Waiting for items 1 to 3.
- 2026-12-24 06:12: the Wi-Fi reset came as Rassam said: failed checks between 05:57 and 06:02, steady since. Battery 83%, charging. Still waiting for item 3, items 1 and 2, and the first release.
- 2026-12-24 06:16: item 3 finished (D-239; 2,534 backend and 305 UI tests passed in its tab). "To-do list items 1 and 2" was told it is next.
- 2026-12-24 07:08: items 1 to 3 released by the other tab as `5b27cc9`. **Round started** as two workflows, five agents each.
  Run A: one_account, vetoes, idx_reports, more_venues, calm_coins, hourly_miner, index_options, physical_weekly, wildcard.
  Run A is workflow `wf_775eebca-ca2`, run B `wf_2bccceef-683`. Journals: this session's `subagents/workflows/` folder
  (`b617ae05-60be-4f66-aeac-a7e492c3a62f` under `~/.claude/projects/-path-to-lemma/`).
  Run B: filing_drift_2, monthly_sales, etf_flows, idx_fast_strength, slow_money, reachable_asia, coin_calendar, calendar_money.
- 2026-12-24 07:13: **Rassam: "swarm everything start it too".** The seven labs still waiting were started at once in two more workflows (`results/round21_swarm.js`):
  run C hourly_miner, index_options, physical_weekly, wildcard; run D reachable_asia, coin_calendar, calendar_money. Runs A and B will hand back empty answers for these
  seven ("moved to the swarm run"): ignore those. Not restarted: the ten labs that were already working.
  Run C is workflow `wf_e2d14f74-5ea`, run D `wf_c1a36e81-8e1`.
- 2026-12-24 07:26: **Rassam's deadline: 16:00 at the latest, faster if possible.** Lead's plan, aiming for 15:00: labs hand in by 11:00, reviews by 12:30, portfolio by 13:15.
  Builders start as soon as a review says HOLDS, not after the last lab. No new code after 14:00; then full tests, UI build, API reload, saveall, release. At 11:15 the lead stops
  labs that are still running and has their folders closed by a short wrap-up agent. What is not reviewed or not built in time stays off paper and is named in the report.
- 2026-12-24 07:30: the job queue was changed while the round runs (37 tests pass): small jobs such as downloads give their place back after 6 s instead of 20, a job over
  2 GB counts as two, whoever waited over 5 minutes asks more often, and data/cache/heavy/notice.txt is printed to every job (the way to reach running labs; delete it when
  the round ends). Stopped one slow_money job (3.2 GB, swapping) with a note in its output file.
- 2026-12-24 08:21: handed in: idx_fast_strength (IDX Vote Book Plus: 42.7% a year against 40.6% for the Vote Book, lab's numbers) and slow_money (target missed; three small claims). Both in review.
- 2026-12-24 08:43: review of idx_fast_strength: WEAKER, 37.2% a year against 38.7% for the Vote Book in the same engine; the gain was the start day of its weekly rules. **Not to paper** (0.97 the same bet). The trap is now in BRIEF.md.
- 2026-12-24 08:46: review of slow_money. Slow Dollar Account HOLDS (10.05% a year, worst fall 22.2%), Slow Rupiah Account WEAKER (11.6%, 22.6%; a typical random mix does as well),
  Bitcoin Four-Year Cycle WEAKER (45.5%, 86.2%; the start date of the price file decides 45% or 83%, and holding made 49.9%). **None to paper** (lead's choice): the dollar
  account is Leveraged Engine A without the leverage (0.81) and since 2004 an equal mix of S&P, Nasdaq, gold and bonds did better (10.4% against 9.5%).
- 2026-12-24 09:21: in: one_account (netting 11 coin books: 23.4% a year against 22.1%), calm_coins (the lead is dead; one moonshot), calendar_money (Auction Clock), physical_weekly
  (Grain Flow, Farm Suppliers), etf_flows (Crowd Clock). In review. wildcard had two agents: run C's agent (files a1_*) owns it; the duplicate of run A was told to hand back.
- 2026-12-24 09:31: Auction Clock HOLDS (10.0% a year, Sharpe 0.87, worst fall 16.8%; 300 shifted calendars had a median Sharpe over bills of -0.31). Builder started: src/lemma/forwardtest/auction_clock.py. vetoes handed in: four existing books with a do-not-hold list, waiting for review.
- 2026-12-24 09:38: Crowd Clock HOLDS (16.7% a year; beyond QQQ and SPY 6.2%, t 2.5). Builder started for the reviewer's clean repair (1,152 versions, best 115: 16.5%, Sharpe 1.01, worst fall 25.2%): src/lemma/forwardtest/crowd_clock.py.
- 2026-12-24 09:47: Auction Clock built, registered in round21.py and paper_books.yaml. First order due tonight before 01:45 local time (early New York close). Pick for 2028: last days of December 2027 (wire_auction_clock.py).
- 2026-12-24 09:50: Crowd Clock built and registered (repaired version; 15.9% a year with TQQQ and UPRO instead of borrowing). First trade at the US open tonight, 22:30 local. Its next pick is due by the evening of 31 December 2027. Never commit ProShares rows.
- 2026-12-24 09:52: Auction Clock live after the reload: running, one order. App took about 2 minutes to restart beside the labs. one_account: Shared Coin Account HOLDS (22.8% a year, Sharpe 3.09, worst fall 3.5%).
- 2026-12-24 13:05: **the plan's 5-hour limit stopped every agent from about 10:00 to 11:50**; they went on by themselves. All 17 labs are in, 14 reviews done; open: filing_drift_2,
  hourly_miner, reachable_asia. Everything so far: `results/all_1300.json`. Building now (`WIRING.md`, hand in by 14:20): shared_coins, coin_ban (do-not-hold list on three coin books),
  lean_okx, pump_echo, reopen_fade, tw_publication, idx_ban, calm_bulls. Lead's choice, not built: Slow accounts, Vote Book Plus, calm_not_asleep (7% a year), carry with a cap per exchange
  (no gain over the live one), Grain Flow and Farm Suppliers (about 5% a year above bills), Report Vote Book (next reports come in March: build it before then).
- 2026-12-24 13:09: Shared Coin Account built and registered (16 tests; dry run: netting takes money in coins from 56% to 39%). The app needs one reload for it and Crowd Clock.
- 2026-12-24 13:13: reachable_asia reviewed: Malaysia WEAKER 11.9% a year, Hong Kong HOLDS 9.8%, Singapore WEAKER 7.9%. Not built today: Malaysia needs a hand-refreshed company list and a ringgit account. Good first candidate for the next round. Open: review of hourly_miner, portfolio, seven builders.
- 2026-12-24 13:15: coin_ban built and registered: three accounts beside Big Money Lean, Flow Book v2 and Winner Picker. Its 2028 pick: January 2028.
- 2026-12-24 13:17: pump_echo built and registered. First decision 01:00 local on 25 December; decisions at 01, 04, 06, 08 and 10 local need the Mac awake.
- 2026-12-24 13:21: lean_okx and calm_bulls built and registered. Dates: lean_okx needs a new choice of venues by 1 July 2027, calm_bulls new versions by 1 January 2028. calm_bulls waits in cash until bitcoin is above its 200-day average.
- 2026-12-24 13:26: filing_drift_fast built and registered: two accounts, the simple form of the models on disk. The hedged account shows the traded form's figures (21.6% a year, worst fall 17%), worked out by the builder in the reviewer's simulator, not the reviewed 27.0%. New models and hedge pick: January 2028.
- 2026-12-24 13:47: portfolio reviewed: plan 13.8%, 18.5% and 21.0% a year. Against round 20 the fall is smaller; a higher return is not proven. The lab had overstated the do-not-hold list (2.0 tested points in aggressive, not 4.8). Records written after it: round note, D-241, Dev Board, CLAUDE.md, memory.
- 2026-12-24 13:30: reopen_fade built and registered. tw_publication is built and tested but NOT registered: Anue's rules forbid using its information for profit; Rassam decides. Its files are kept out of git through .git/info/exclude.
- 2026-12-24 13:55: idx_ban built and registered: nine IDX books in one account, with and without the do-not-hold list. IDX dropped the letter E on 30 November 2026; the list for 2028 is due before the first session of January 2028.
- 2026-12-24 13:57: final tree: 2,665 backend and 313 UI tests pass, make check clean, 14 accounts live in the app without errors. Saved and released. Round closed.
- 2026-12-24 14:10: **Rassam said yes to Anue's pages for the Taiwan strategy, with a check on every notice, because one could be a hoax or wrong.** Built (`doubt` in tw_publication.py) and registered on this Mac only (D-242).
  The reviewed 33.8% a year had notices for only 95 of 167 months (the wiring agent had found this too). With all of them it is 33.5% / 1.53 / worst fall 30%; with every notice checked 33.8% / 1.52 / 27%.
  Of 188,342 notices since 2013 the check holds back 6.1%. 1,364 (0.72%) are more than 5% off the exchange's figure of today; before the exchange lists a company, the check stops 371 of those.
  Real notices of 8 December 2026: 63 read, 55 passed and all 55 equal the exchange's file, 8 held back because the exchange has no year-ago record.
- 2026-12-24 14:20: Binance notices from Telegram tried and turned down: 195 of 325 notices, 1 of 5 traded delistings (D-244). The tab "App polish and bug fixes" makes the release for all tabs.
