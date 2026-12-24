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

## 2026-12-25, 02:00 (tab "Round 22 strategy batch closeout")
**Round 22 is finished (D-247): 33 claims, 24 held, 9 weaker, none broke. Ten new paper accounts have been running since 02:00 on 25 December**, beside the 58 that already ran. Released on Rassam's
word, typed before he slept. Results: [[2026-12-25 Strategies round 22]].
**Next tab, start here:**
1. **Do the ten accounts trade?** `GET /api/paper-books`, round 22. At 02:05 Coin Pick Book held 59 positions, Lean All Exchanges 84, and Crash Net had its orders out; the others wait for their hour. Local times: Venue Fade looks at 07:50 and trades just after 08:00, Coin Pick Book and Lean All Exchanges after midnight UTC, Weekend
   Snapback from Saturday 11:00, the US ones at the next New York session, IDX Vote Book sooner at the next Jakarta session. The Mac must be awake.
2. After the first midnight UTC the first Venue Fade short should show `late_h` 0.0 in its ledger. Before the repair it was about six minutes late.
3. The IDX swing scan has not yet run with the new order of picks. Look at the Screener after the next one.
4. The check of the portfolio by a second agent (`scripts/research/round22/review_portfolio/`) was still running. If it changes a number, correct "The books together, as one account" in the round note.
**Lessons of the night:** a new `round<N>.py` and its catalogue entries wait for the reload; rule files and scan code do not. D-064 looks like a bug and is Rassam's own rule: search the Decision Log first.
**Not checked:** a real midnight sale, a real weekend entry, a crash fill, opening-auction prices, Windows. Filing Drift on fresh news had no second reader.
**Waits for Rassam:** keep the hourly holding limits of D-064? Score the 31 old journal picks again with the honest prices? Publish new Mac and Windows downloads (they still hold the code of 24 December)?
**Running elsewhere:** round 22's portfolio review (tab "Round 22 strategy batch testing").

## 2026-12-24, 15:45 (tab "App polish and bug fixes")
**Done (D-245):** the seven reasons tabs did not load, bot runs that survive a page reload, the Practice account from up to 89.8 s to about 3 s, two wrong figures (Bitcoin's day change, the stablecoin total),
Try again on every failed screen, layout fixes on every screen. Released together with round 21 and the daily plan tab's work (D-243).
**Done after it (D-246):** guards so these faults do not come back: GitHub runs the tests before any update or download, `make app-check` looks at the running app, two source tests, and the release check refuses private
paths. The Mac account name is out of every file and out of the history, so commit numbers from before 15:20 changed. Winter Shield and Snapback Shield no longer stop on whole-number volumes.
**Downloads:** `v2026.12.24.1` (commit `58a0c90`) is out for both Macs and Windows, opened and read here, not installed on a Windows PC. The five older downloads still hold the Mac account name in 8 to 14 notes. Open question for Rassam, asked 24 December and not answered: delete those five? It cannot be undone, so no tab does it without a yes.
**Not checked:** a real Yahoo outage, and placing an order or starting a backtest by hand from the new screens (the checks only read).
**Tonight:** Leveraged Engine A and B make their first trades at the US open, 22:30 local. The Mac must be awake.
**Waits for Rassam:** an app window that was open during the release needs one reload. `--timeout-graceful-shutdown 5` in the Makefile starts to work when `make api` itself starts again, at the next login. GitHub still shows
an old commit to someone who knows its full number; only GitHub Support can delete those.
**Running elsewhere:** round 22 (tab "Round 22 strategy batch testing").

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

## 2026-12-24, 07:10 (tab "To-do list items 1 and 2")
**To-do items 1 and 2 are finished: price forecasts from 1 day to 3 years (D-240). Nothing is half done.** Released by this tab on Rassam's word, with new Mac and
Windows downloads (tag `v2026.12.24`, his explicit yes). The downloads are out since 07:28, all three from commit `5b27cc9`, and `release_check.py --after` passes. Nobody has installed them yet. They were built before round 21, so its new
accounts (`bee8fb9`) are not in them; that needs a new version tag, on Rassam's yes. This tab closed at 14:10 on 24 December with nothing running.
**Next tab, start here:**
1. **Round 21 ran after this and is finished** (D-241, entry above).
2. **What predicts and what does not:** ranges hold (75% to 88% against 80% promised, up to 3 months). Direction does not, on any span, for indexes, currencies, commodities, IDX stocks or coins: trend, 5-year value, volatility, yield
   curve, VIX, IHSG trend, breadth, foreign buying, momentum rank, profit surprise, funding, premium. Do not test those again as plain direction signals.
3. **One lead for round 21:** each month the calmest fifth of coins beat the wildest by about 3% (perps after funding +2.6%, 90% interval 0.0 to 5.5), all five test years, but -0.5% on 2019 to mid-2022 and a -19% month. Seen after the test, before
   fees. "Chance of beating Bitcoin" and "chance of beating the IHSG" as rankings do not work.
4. **To refit:** `scripts/research/horizons/`: `markets.py design`, `markets.py test`, `fit_markets.py`; `idx_stocks.py` and `coins.py` with `fit`, then always `after_checks.py`. All through `scripts/heavy.py`.
5. Evidence: [[2026-12-24 Forecasts from a day to three years]]. The test years are spent for these questions.
- **Waits for Rassam:** whether the older "Next week" and "Next day" panels should go, since the new one covers them with slightly different figures.
- **Not done:** the forecasts are not logged and scored live yet; Windows and a screen reader were not tried.

## 2026-12-24, 06:15 (tab "To-do list recall")
**To-do item 3 is finished: the question history on the Desk (D-239). Nothing is half done. Released with D-240.**
**Next tab, start here:**
1. All four to-do items of 24 December are finished: 1 and 2 in D-240, 3 here, round 21 in D-241. Nothing from this tab is left to pick up; it was closed after "saveall".
2. Built into the app on :8000 and the API is reloaded. Checks on that tree: 2,534 backend tests, 305 UI tests, `make check`, lint and `ui/tests/look/cut-off.js` pass.
3. Files: `src/lemma/core/run_log.py` (new), `core/claude_cli.py` (`stream_bot`, `runs_dir`), `api/app.py` (two routes), `ui/src/desk/History.tsx`, `asked.ts`, `history.css` (new), `runs.ts`,
   `Team.tsx`, `Report.tsx`, `ui/src/views/DeskView.tsx`, `ui/src/api.ts`, `ui/src/tour/places.ts`, `docs/api.md`, `tests/conftest.py`, `tests/test_run_log.py`, `ui/tests/asked.test.ts`.
4. A test that runs a bot writes to its own folder by itself (`_own_run_logs` in `tests/conftest.py`). Do not write to `logs/runs/` from a script: it is Rassam's history now.
- **Waits for Rassam:** whether Pip's own panel gets a list too; whether a bot should keep working when the app is reloaded (today it stops); whether `logs/test-runs/` (275 made-up runs) can be deleted.
- **Not tried:** a live paid run, the packaged Mac app, Windows.
