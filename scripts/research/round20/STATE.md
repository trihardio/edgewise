# Round 20 state (lead)

**Running since 2026-12-23 07:30.** See the log at the end. Handoff written 2026-12-23 from the tab "MacBook Pro M3 RAM bottleneck". `/round` reads this file first. What Rassam
says when he starts the round wins over anything here.

## The start signal
Rassam will restart VS Code, open a new tab and say only **"start round 20, I'm gonna sleep"**. He asked on 2026-12-23 that everything else be
remembered, so that sentence means all of this file. Ask him nothing.
1. Run `ListAgents`. If another Edgewise tab is busy, do not touch its files.
2. Keep the Mac awake for the night: `caffeinate -is` in the background, and stop it when the round ends. It does not help with the lid shut.
3. Check the queue is on: `make -n test` must come back with "Heavy job". If it runs, look for the `heavy.py --hook` entry in `.claude/settings.local.json`.
4. Say the size in one line, then start with the `round` skill.
5. In the morning he wants: what survived with the real numbers, what went on paper, the choices made for him, how long it took, and whether the queue held.
   The new strategies must also be visible in the app by then: see "Finish" below.
   Do not commit or push: that waits for his "release".

## What Rassam wants
- Same size as round 19 (16 labs, a reviewer for every claimed win). He liked how many strategies it found and how freely it tested.
- **Go off script on ideas.** Old limits and old verdicts are not bans: no cap on versions or parameters, no pass bar, no banned families,
  odd data and strange ideas welcome. Give the labs the open tone of `../round19/BRIEF.md`.
- No deadline: he does not like what it would cut, so it runs overnight. If he gives a time after all, start fewer labs and keep the last hour for review.
- **Put the survivors on paper**, each on its own account, as in `../round19/WIRING.md`. This was in the start message he asked to have remembered, so
  do not ask again. Same bar as round 19: HOLDS, or WEAKER with numbers still positive after costs. Paper only.

## What stays (CLAUDE.md, "Ground rules")
- "Forget CLAUDE.md" worked in round 19 because it dropped limits, and those limits are gone from the file now (D-221). Read the file: it holds
  the ground rules, the lessons and the memory rule below. Round 19's own brief also kept real fills, all costs, a count of every try, and review.
- Every win is rebuilt by an agent that did not build it. In round 19 that broke 1 claim of 28 and lowered 9.

## Make it different from what is on paper
- 25 round 19 books trade since the night of 22 December (`src/lemma/forwardtest/round19.py`). More versions of them add little: Flow Book v2 and
  Flow machine already turned out to be one bet (correlation 0.91).
- For each win, give its correlation with the daily returns of those books (`../round19/*/returns_*.csv`). Say so when it is above about 0.7.
- Read the paper accounts first, but they are only days old: too early to call any of them good or bad.
- The tab "Round 19 crypto strategy grades" was working on 23 December. Look for its result before choosing the crypto labs.
  From that tab: IDX Recovery Leaders is graded C (batch 94c6ad10673c: +1.68R over 323 trades, worst fall 51.6%, all of it from two market
  recoveries). Crypto Delisting Notice Short: A by the rule (batch 5411575d97dd, every announced coin with bars, dead ones included: 112
  trades, +1.27R), but fragile: 43 days, +0.29R without the best five.

## The Mac (8 GB, D-224)
- Tell every lab: heavy scripts go through `.venv/bin/python scripts/heavy.py <command>` from the repo root, in the background. Do not copy round 19's
  own `heavy.py` or the line in its brief that names it: the two queues do not know about each other.
- Two big jobs run at once. A job under 400 MB after 20 seconds gives its place back. A hook sends back scripts that skip the queue, in subagents too.
- In round 19 agents went around the queue 1,387 times and up to 8 Python jobs ran together, which froze the Mac. This queue has not been through a
  real round yet: if labs wait long or the Mac still freezes, write it here and change `SLOTS` or `BIG_MB` in `scripts/heavy.py`.
- One Claude tab, Chrome closed, no Voicebox audio during the round (its voice model takes over 5 GB).

## Finish: show it in the app
Rassam's rule of 2026-12-23, passed on by the tab "Round 19 crypto strategy grades": when a round is done, the app shows everything new. Round 19 put 25
strategies on paper and none was visible on a screen. The round is not finished until these are done:
1. Each new book has its module listed in `src/lemma/forwardtest/round20.py` with `status(market)` like round 19's.
   `forwardtest/books.py` reads every `round<N>.py`; its `start()` still has to be called from `bot.start`.
2. Each has an entry in `config/paper_books.yaml`: name, what it does, main warning, reviewer verdict, yearly returns. The grade is
   worked out from them. `tests/test_books.py` fails for a book without an entry, whatever its round.
3. Every time, without asking: `.venv/bin/python scripts/heavy.py make ui-build`, then `make api-reload` (Rassam, 2026-12-23).
4. Look at the Strategy Tester in the app and at `GET /api/paper-books`: every new book is there with its paper account.

The screen is built (D-226). The voice tab puts it live with its own build on 2026-12-23.

## Time
Round 19 took about 7 hours 15 minutes: roughly 16:50 to 23:00 for search and review, then an hour to wire 25 books. Expect 7 hours or a bit more at
the same size; a replay of round 19 with a strict queue gave 10.5 as the worst case.

## Log
- 2026-12-23: handoff written. No lab, brief or run exists yet.
- 2026-12-23 07:13: Rassam scheduled the round from the tab "Round 20 scheduling and VS Code restart" and is asleep. No VS Code restart: the queue
  hook was tested in that tab and works. That tab also took over the package move (`vault/00-System/Rename to Lemma.md`).
  Order: (1) "Repo public visibility change" says done; (2) move `src/edgewise` to `src/lemma`, full tests, UI build, API restart; (3) start this
  round. If the move fails, put the code back, run the round first and move afterwards. Never move the package during the round.
  The timer lives only in that tab. If the tab is gone, a new one picks up here. No commit or push without "release".
- 2026-12-23 07:28: package move finished and checked (D-228): 2,348 tests pass on the final state, the app on :8000 runs `lemma.api.app`, a live US
  scan read 513 of 513 symbols. The code is `src/lemma`; round 19's scripts still import `edgewise` through the stand-in.
- 2026-12-23 07:30: **round started** as a workflow in the tab "Round 20 scheduling and VS Code restart". Brief: `BRIEF.md`. Sameness tool: `same.py`.
  16 labs: idx_regime, idx_ownership, idx_links, idx_improve, carry, statarb, alpha_miner, attention, onchain, crypto_regime, asia_stocks, us_text,
  us_fundamentals, us_arb, macro_new, wildcard. Then a reviewer per lab that claims a win, a portfolio lab and its review.
  Next, lead only: save the results as `labs.json` and `survivors.json`, wire the survivors (`../round19/WIRING.md`, package name `lemma`), then "Finish".
  Workflow run `wf_987da61a-262`; its script and results are under this tab in `~/.claude/projects/-path-to-lemma/`
  (`b6894baf-63d0-43c3-8e3a-0a9ce68bb79a/workflows/`). Resume in the same tab with `resumeFromRunId`.
- 2026-12-23 10:55: **network trouble.** From 09:31 to 10:43 the connection dropped again and again: Wi-Fi signal -82 dBm with the lid shut, link down to 6 Mbps. The labs'
  own downloads made it worse, but the router needs 1 to 3 s even with almost no traffic, so the cause is the signal. 12 labs and 2 reviews died with "ECONNRESET" and the portfolio step started without them. Stopped that run and three
  leftover download jobs. Finished work is safe in `results/`: idx_regime (no win), idx_links (1 claim, reviewed), idx_improve (1 claim), statarb (2 claims).
  Restarted as a second workflow: the 12 labs go on from their folders, the 2 reviews go on, every agent is tried again when it dies. New: `net.py`.
  Second run: `wf_8eb309f4-101` (task w4158an43). Its journal is in this tab's `subagents/workflows/` folder.
- 2026-12-23 13:50: the connection dropped again around 13:07-13:11: idx_ownership and attention died ("ECONNRESET") and wait for a replacement agent. The rest goes on. Signal still -83 dBm, lid shut.
- 2026-12-23 14:52: third drop, 14:21 to 14:25: asia_stocks, us_fundamentals, us_arb, macro_new and wildcard died and are being replaced; idx_ownership and attention run again. Download cap lowered to 200 KB/s.
- 2026-12-23 15:10: Rassam opened the lid or moved the Mac: signal -62 dBm, link 648 Mbps, internet 12 ms, no loss. Download cap back up to 2 MB/s.
- 2026-12-23 15:20: Rassam asked for more speed. us_arb, macro_new and wildcard run in a second workflow ("fast lane"); the first run skips them (note at the end of BRIEF.md) and its portfolio lab waits for `results/fast_done.txt`, which the lead writes. Builders wire the reviewed winners (idx_vote, crash_net, weekend_snapback) while the labs still run.
- 2026-12-23 15:55: **the queue jammed**: 35 jobs waited up to 35 minutes. One reviewer's two job chains kept both places after shrinking to 250 MB (size was measured once), and every waiting job ran `ps` each second (load 114). Opened the stuck place by renaming `data/cache/heavy/1.lock`; nothing was killed. `scripts/heavy.py` now measures again every 20 s and waits about 5 s between turns (tests/test_heavy.py). Not committed.
- 2026-12-23 16:18: jobs queued before the 15:55 fix still ran the old rule and jammed again (29 waiting, load only 5). A helper in this tab (`unjam.py`, scratchpad) opens a place when its holders use under 400 MB, until those jobs are gone: 29 to 22 waiting in 75 s. The Mac has been off the charger since about 15:20.
- 2026-12-23 16:35: **if the Mac or VS Code died:** the workflows are gone, the files are not. Finished: results in `results/` and in the `journal.jsonl` of
  `wf_987da61a-262`, `wf_8eb309f4-101` and `wf_ad7b80bc-828` (this tab's `subagents/workflows/`). Go on from the lab folders and their NOTES.md. Labs not finished
  at 16:35: us_text, attention, asia_stocks, us_fundamentals, us_arb, macro_new, wildcard. Reviews not finished: alpha_miner, carry, onchain, idx_ownership.
  Builders at work: `src/lemma/forwardtest/` crash_net, weekend_snapback, idx_vote.
- 2026-12-23 16:40: **paused by Rassam: weekly plan limit at 99%.** Continue at about 21:06, after the reset at 21:01 (a timer in this tab; if the tab is gone, a new one
  starts here). Both workflows, both builders and the labs' jobs were stopped on purpose; nothing failed. Builders to continue with SendMessage: aa8ec4362b2714d54 (Crash
  Net, Weekend Snapback), a9c4f12978cd14f16 (IDX Vote Book). Open labs and reviews: the list in the 16:35 entry. Run at most 6 agents at once.
  Correction: the review of carry finished before the stop. Still open: reviews of alpha_miner, onchain, idx_ownership. `lab_us_arb_2`, `lab_macro_new_2` and `lab_wildcard_2` in `results/` are empty "moved to the fast lane" answers: those three labs are NOT done.
- 2026-12-23 16:55: **Rassam goes on in a new tab** (the 21:06 timer is cancelled). In a new tab the old workflows and builders cannot be resumed: start one new workflow from
  `results/round20-continued-wf_8eb309f4-101.js` with only the open labs and reviews, at most 6 agents at once, and give the three half-built paper modules to new builders.
  First check the plan limit has reset, the charger, the Wi-Fi (`ping 1.1.1.1`), and that no other tab runs the round. Keep the Mac awake with `caffeinate -is`.
  **Extra lab `insider_crypto`, asked by Rassam:** a strategy from the insider data for coins. Details and the pop-up alert he also wants: `vault/00-System/Handoff.md`.
- 2026-12-23 21:02: **third run started** in the tab "Round 20 handoff", after the limit reset. One workflow: reviews of alpha_miner, onchain, idx_ownership; labs attention, us_text,
  us_arb, macro_new, wildcard, insider_crypto (new), us_fundamentals, asia_stocks, each with a review; then portfolio and its review. Five agents at once, plus one builder outside
  it for Crash Net, Weekend Snapback and IDX Vote Book, then small-coin carry and As-One Seller. The two-lane rule is gone from `BRIEF.md`. The Mac was on battery (87%) at the start.
  Rassam is asleep: no questions, list the choices at the end. MSCI removals stays off paper: 1% a year is below Treasury bills.
- 2026-12-23 21:11: workflow `wf_6424330d-9e7` (script `results/round20-finish.js`) runs in the tab "Round 20 handoff"; its journal is in that tab's `subagents/workflows/`. First review back: Miner All
  WEAKER, 21.5% a year, worst fall 13.6% (use `review_alpha_miner/returns_miner_all_corrected.csv` and the version without the five round 11 open-interest and long/short facts). The pop-up
  with a ding is built and live (D-229). Battery 81%, not charging, about 6% down in 10 minutes. If the Mac dies: labs go on from their folders, builder from `WIRING_NOTES.md`.
- 2026-12-23 21:23: the three open reviews are back and saved in `results/review_*.journal.json`: Quarter Opener HOLDS (16.4%, worst fall 16.9%), Miner All WEAKER (21.5%, 13.6%), Miner New BROKEN,
  Exchange drain WEAKER (4.6%, 11.6%), ETF money WEAKER (5.2%, 24.8%). To paper: Quarter Opener (first: its entries fall at the start of January) and Miner All, given to the same builder. Not to paper
  (lead's choice while Rassam sleeps): Exchange drain (0.2% a year at double costs) and ETF money (3.3% to 11.7% with the start date alone): about what Treasury bills pay.
  **To do, one agent, when the builder is done:** Flow Machine (round 19, on paper) reads the five leaky facts (`oi`, `oiv`, `ls`, `tta`, `ttp` in `../round19/wire_flow_machine.py`). Flow Book v2 and ML Book were
  checked for this leak, Flow Machine was not. Rebuild it with those facts hidden, then removed, and correct its entry in `config/paper_books.yaml` if the return drops. Live trading cannot have the leak.
- 2026-12-23 21:46: `.gitignore` keeps every round's `data/` folders, arrays and compiled files out of git from round 20 on (10 GB of downloads; about 15 MB of code, notes and results stays in). New downloads belong in `<lab>/data/`.
- 2026-12-23 22:15: **Rassam: "When you're done, save all and release."** So after "Finish": saveall, then release (both in `vault/00-System/Trigger Words.md`). The tab "Creating a public GitHub repo" waits with the full release until this round is done and has `scripts/release_check.py`. The repo is public. All seven paper modules are built and tested, not registered yet (`WIRING_NOTES.md`).
- 2026-12-23 22:29: seven books live since 22:23 (D-233); Flow Machine checked, clean, figures stay. The other tab's release is out (61bc558, 2,410 tests); its later ui/src/desk files and notes go into our release. us_text done: Paper Sellers short 4.7%, not reviewed. Yahoo's blank closes of 22 December are repaired in `stock_book.py`; US books catch up at 22:30 to 22:50.
- 2026-12-23 22:31: **handover at the very end.** Rassam keeps the tab "Creating a public GitHub repo" open to finalise everything. After saveall and release, send it ONE message (`ListAgents` for the
  address): commit hash; what was tested and what failed; what still runs, with process ids; anything half done and the file to start from; what waits for Rassam; dated work. Its uncommitted
  files belong in our release: `ui/src/desk/live.ts`, `StepView.tsx`, `Activity.tsx`, `ui/tests/live.test.ts`, D-232, the Handoff entry. If there is no release, say why and leave the tree as it is.
- 2026-12-23 22:57: Winter Shield (22.3%, worst fall 21.3%) and Snapback Shield (16.1%, 21.3%) both HOLD; a builder makes `us_shield.py`. New claims, not reviewed: Watched Winners 17.8%, Kick-off short 34.4%, Upgrade fade 18%, Prize fade 36.1% (moonshot), Physical book 6.3%, Paper Sellers short 4.7%.
- 2026-12-23 23:31: `us_shield.py` (Winter Shield, Snapback Shield) registered and live, first decision after the US close of 23 December. Fault of tonight's lost-day repair fixed: one fund without hourly bars stopped the whole read. A builder checks whether the Physical book can run live (WEAKER, 5.5% above bills).
- 2026-12-23 23:32: **Physical book stays off paper** (lead's choice). Half of its crop sales (soybean meal and oil, cotton, rice) need a free api.data.gov key, which only Rassam can sign up for, and European gasoil has
  no free live price: the reviewer's book held it at zero return since March 2024. The reviewed book made about nothing since 2023 (Sharpe -0.02). Details and a new keyless USDA source for
  corn, soybeans and wheat: end of `WIRING_NOTES.md`. **Waits for Rassam:** does he want that key?
- 2026-12-23 23:33: Paper Sellers short WEAKER, 1.9% a year with a 23.3% worst fall: below Treasury bills, stays off paper.
- 2026-12-24 01:00: **every lab and every review is finished**; the portfolio test runs since 00:44, its review follows. Reviewer's numbers (% a year / worst fall): Watched Winners HOLDS 16.8/16.7,
  Kick-off short HOLDS 32.8/8.0 (on $5,000 only), Upgrade fade HOLDS 18.7/19.7, Prize fade HOLDS 31.8/21.4 (moonshot, lost 16% in the last 12 months), Filing Drift HOLDS 21.4/40 (paper uses the
  simple form, 19.2/21), Taiwan sales main board HOLDS 25.6/61.7, second board HOLDS 28.2/42.7 (moonshot), Big Money Lean HOLDS 52.7/20.8, Team & Fund Exit WEAKER 28.5/18.1 (only with a 50% stop:
  without it one coin wipes the account out). Results saved in `results/`.
- 2026-12-24 01:00: five builders started for these nine: `big_money_lean`, `team_fund_exit`; `kickoff_short`, `upgrade_fade`, `prize_fade`; `filing_drift`; `tw_sales` (two accounts); `watched_winners`.
  The lead registers them in `round20.py` and `config/paper_books.yaml`, then: full tests, UI build, API reload, saveall, release, handover message.
- 2026-12-24 01:05: **portfolio lab finished**, its review runs. Six books: Flow Book v2, Big Money Lean, IDX Vote Book, IDX Neural Three, US Engine A, Filing Drift. Planned after its own cut for
  luck: steady 14.6% a year, aggressive 20.3%, moonshot 23.7% (tested 44.7, 61.6, 76.6). `portfolio/report.md` saved by the lead from the lab's answer, because the lab could not write it.
- 2026-12-24 01:05: Rassam asked for more speed: builders split to seven (Team & Fund Exit and Kick-off short have their own), full tests and the UI build started early.
- 2026-12-24 01:09: **the workflow is finished: all 17 labs, all reviews, the portfolio and its review.** Portfolio review: arithmetic right, planned growth fair (14, 20 and 23% a year), the tested
  45, 62 and 77% are mostly hindsight in the choice of books: quote 27, 32 and 33%. The moonshot's chance of losing half in 3 years is about 8%, not 3.7%: run its crypto at 1.75x at most, or drop it.
  Early full tests at 01:06: 2,423 passed; `make check` passed. Left: seven builders, registration, tests again, API reload, saveall, release, handover message.
- 2026-12-24 01:14: `team_fund_exit.py` registered (the simple form with the 50% stop: 32.5% a year, worst fall 22.3%), 23 tests passed, API reloaded.
- 2026-12-24 01:20: `kickoff_short.py` registered ($5,000 account; about 21% a year at today's borrow limits), 17 tests passed, API reloaded.
- 2026-12-24 01:29: `tw_sales.py` registered (two accounts of TWD 3,000,000, run with the US books); the Strategy Tester got a "Taiwan stocks" group. 32 tests passed. **For Rassam:** the lab read its
  Taiwan sales history from `mopsov.twse.com.tw`, whose robots.txt closes it to scripts; nobody noticed until the wiring. The live book does not touch it: it reads the exchange's open data files, and all
  1,990 November figures are equal. First decision Monday 11 January 2027 from 17:00 Taipei; the Mac must be awake about two minutes before Tuesday 09:00.
- 2026-12-24 01:32: registered `big_money_lean.py`, `upgrade_fade.py`, `prize_fade.py`, `filing_drift.py`; API reloaded. Only `watched_winners.py` is still being built. Prize Fade shows 28.6% a year and a
  24.5% fall, not the reviewer's 31.8 and 21.4: 183 of its 597 tested starts stood at another hour, most of them before the notice was out.
- Three faults in shared code, found by the builders and fixed with tests: a cut-off price list from Binance would have closed whole books (`flow_book.prices` now raises); one stock that kept a day Yahoo lost
  stopped the repair for all others (`stock_book._lost_days`); books that trade at the close knew no early closes (`stock_book.closing`: New York stops at 13:00 on 24 December).
- 2026-12-24 02:30: `watched_winners.py` registered under its own label "Several markets"; UI built, API reloaded: **all eighteen strategies are live**. The full tests of 01:35 had 10 failures and 7 errors: eight
  from the new guard on short price lists (tests use made-up exchanges of a few coins; `tests/conftest.py` says so now), the rest from Watched Winners while it was being written. Full tests run again.
- **Round 20 is finished.** Next: saveall, release, handover message.
- 2026-12-24 02:41: final full tests: 2,521 passed, none failed; `make check` passed; 282 UI tests passed. Saveall done; release follows.
- 2026-12-24 02:36: released as `3274ea8`. Rassam skipped the api.data.gov key, so the Physical book stays off.
- 2026-12-24 03:50: **the round is closed.** Only one look is left: the four US books that waited for data of 22 December, from about 10:00 WIB. What to check and where: top entry of `vault/00-System/Handoff.md`.
