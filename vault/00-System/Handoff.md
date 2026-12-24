---
type: system
tags: [system, handoff]
updated: 2026-12-25
source: claude
---
# Handoff

Where the last closed tab left off, for any new or running Claude tab. Written on Rassam's word "saveall"
([[Trigger Words]]). Newest first; keep the latest five. This note points to the work, and the linked notes hold the
detail. Check the state of a file before relying on a line here.

## 2026-12-25, 03:30 (tab "Round 22 strategy batch testing")
**Nothing is half done.** This tab ran the research of round 22: 20 labs, their reviewers and the portfolio test. The tab "Round 22 strategy batch closeout" put the results on paper and released them (entry below).
- **Done:** 33 claims tested in 54,390 versions: 24 held, 9 came out weaker, none broke. 239 ideas were dropped. A second agent rebuilt the portfolio plan exactly, and corrected its figures: 13.0, 17.6 or 19.5% a year at the
  three sizes, with a bad-case fall of 25, 35 or 39%. Expect 53% green days, 58 to 59% green weeks and 65 to 66% green months. Green every day was not found.
- **Weak spot of that plan:** Flow Book carries it. Cut its return as hard as the others and the plan makes 11.7, 14.9 or 16.3% a year.
**Next tab, start here:**
1. For the ten new accounts, follow the closeout entry below.
2. For the next round, read `scripts/research/round22/STATE.md`, then `results/next.md` in the same folder. The first lead is both lean accounts in one account (Dev Board).
**Running:** nothing from this tab once it is closed. Its `caffeinate -is` ends with it; Rassam keeps the Mac awake himself with the app Vorssaint.
**Waits for Rassam:** nothing.

## 2026-12-25, 03:35 (tab "App polish and bug fixes")
**Nothing is half done.** Everything this tab changed is released (D-245, D-246). At 03:28 the running app had 68 paper accounts, none with an error, and the release check passed.
- **Done (D-245):** the seven reasons tabs did not load, bot runs that survive a page reload, the Practice account from up to 89.8 s to about 3 s, two wrong figures (Bitcoin's day change, the stablecoin total),
  Try again on every failed screen, layout fixes on every screen.
- **Done (D-246), so these faults do not come back:** GitHub runs the tests before any update or download, `make app-check` opens every screen of the running app, two source tests, and the release check refuses private
  paths. The Mac account name is out of every file and out of the history, so commit numbers from before 24 December, 15:20 changed.
**Next tab, start here:**
1. **After about 10:00 local on 25 December, look at Winter Shield and Snapback Shield** (`GET /api/paper-books`), together with Leveraged Engine A and B below. Each has 10 orders queued since 24 December, 15:36, when their
   stop on whole-number volumes was repaired; this is their first session. Before 10:00, orders without positions are normal: all four record a session 5 hours after the usual New York close, also on a short day.
**Not checked:** a real Yahoo outage, placing an order or starting a backtest by hand from the new screens (the checks only read), and the app on a Windows PC.
**Good to know:** an app window that was open during a release needs one reload. GitHub still shows an old commit to someone who knows its full number; only GitHub Support can delete those. The undo copy of the old
history is `~/lemma-undo-2026-12-24/` on Rassam's Mac; it holds the account name, so never upload it.
`--timeout-graceful-shutdown 5` in the Makefile starts to work when `make api` itself starts again, at the next login. The app rewrote the 23 December IDX brief at 03:29; that uncommitted change is the app's, not a tab's.
**Waits for Rassam:** nothing.

## 2026-12-25, 03:30 (tab "Lemma app daily plan")
**Nothing is half done.** Everything this tab changed is released.
- **Done (D-243):** Leveraged Engine A and B had never started, because Yahoo lost bitcoin's 23 December bar. A lost day now comes from Binance, and A no longer waits for bitcoin.
- **Done:** two tabs can run `tests/test_strategy_editor.py` at the same time. Each run has its own file and strategy name; before, they broke each other's run.
**Next tab, start here:**
1. **After about 10:00 local on 25 December, look at the first trades of Leveraged Engine A and B** (`GET /api/paper-books`). Expected at the 24 December opening price: A holds TQQQ 7.0%, SOXL 2.6%, BIL 90.4%;
   B holds SOXL 2.3%, BIL 97.7%. Until then "orders queued, no positions" is normal: these two accounts record a session 5 hours after the usual New York close. The Mac must be awake.
2. B holds no bitcoin on purpose: on 23 December the price was below its 20, 50, 100 and 200-day averages.
**Waits for Rassam:** nothing from this tab. His reminder about the Claude weekly usage reset is in the Mac's Reminders app, 25 December 12:00.

## 2026-12-25, 03:35 (tab "Round 22 strategy batch closeout")
**Round 22 is finished (D-247): 33 claims, 24 held, 9 weaker, none broke. Ten new paper accounts have been running since 02:00 on 25 December**, beside the 58 that already ran. Released on Rassam's
word, typed before he slept. Results: [[2026-12-25 Strategies round 22]].
**Next tab, start here:**
1. **Do the ten accounts trade?** `GET /api/paper-books`, round 22. At 02:05 Coin Pick Book held 59 positions, Lean All Exchanges 84, and Crash Net had its orders out; the others wait for their hour. Local times: Venue Fade looks at 07:50 and trades just after 08:00, Coin Pick Book and Lean All Exchanges after midnight UTC, Weekend
   Snapback from Saturday 11:00, the US ones at the next New York session, IDX Vote Book sooner at the next Jakarta session. The Mac must be awake.
2. After the first midnight UTC the first Venue Fade short should show `late_h` 0.0 in its ledger. Before the repair it was about six minutes late.
3. The new order of IDX swing picks works in a real brief: the app rewrote the one of 23 December at 03:29 on 25 December, with 15 swing picks "ordered by how many of six scores agree". Not yet looked at: the Ranking column in the Screener after a new IDX swing scan.
4. The portfolio was checked by a second agent after the release (`17f5601`): it rebuilds exactly, the plan is 13.0 / 17.6 / 19.5% a year, and no decision changes. Released with D-248.
**Lessons of the night:** a new `round<N>.py` and its catalogue entries wait for the reload; rule files and scan code do not. D-064 looks like a bug and is Rassam's own rule: search the Decision Log first.
**Not checked:** a real midnight sale, a real weekend entry, a crash fill, opening-auction prices, Windows. Filing Drift on fresh news had no second reader.
**Rassam answered (D-248):** the hourly limits of D-064 stay, the 31 old picks keep their scores, new downloads are published as `v2026.12.25`, and the five old downloads are deleted. Nothing waits.
**Half done:** nothing. Commits `17f5601` (D-247) and `3ab3a50` (D-248) are on GitHub with all tests green, and the downloads `v2026.12.25` were looked at from the inside, not installed. Only notes are uncommitted.
**Running:** nothing of this tab. Rassam keeps the Mac awake himself with the app Vorssaint (seen running), so no `caffeinate` is needed.

## 2026-12-24, round 21 (tab "Round 21 strategy batch testing")
**Round 21 is finished (D-241): 27 claims, 22 held, 5 weaker, none broke. The survivors run on paper.** Released on Rassam's word, typed before he slept.
**Next tab, start here:**
1. **Do the new accounts trade?** `GET /api/paper-books`, round 21. Auction Clock makes its first order by 01:45 local on 25 December, Crowd Clock trades from 22:30 on 24 December, Pump Echo decides at
   01, 04, 06, 08 and 10 local. The Mac must be awake. The two Nine IDX Books accounts decide
   first around 17:45 Jakarta time on 28 December, for the open of 29 December, if the exchange trades on both days.
2. **Compare changed books with their originals** (Flow Book v2, Big Money Lean, Winner Picker, Filing Drift, Nine IDX Books). The tests promise 1 to 3 points a year from the do-not-hold list, so weeks prove nothing.
3. **Portfolio:** plan 13.8%, 18.5% and 21.0% a year. Better than round 20 in the size of the fall, not proven in return. No account trades it.

**Answered by Rassam since:** yes to Anue's pages with a check on every notice (D-242): Taiwan Sales, publication day, runs on this Mac only, and its files stay out of git (`.git/info/exclude`), so do not
force-add them. Yahoo and Binance's website stay (D-243); Binance's Telegram channel misses too many notices to replace it (D-244).
**Half done:** nothing. Next to build: Report Vote Book before March 2027; dead IDX companies in the price table ([[Dev Board]]).
**Where things are:** results `vault/30-Research/2026-12-24 Strategies round 21.md`, dropped ideas in the note beside it, log `scripts/research/round21/STATE.md`, how to wire a book
`scripts/research/round21/WIRING.md`.
