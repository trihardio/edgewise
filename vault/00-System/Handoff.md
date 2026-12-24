---
type: system
tags: [system, handoff]
updated: 2026-12-24
source: claude
---
# Handoff

Where the last closed tab left off, for any new or running Claude tab. Written on Rassam's word "saveall"
([[Trigger Words]]). Newest first; keep the latest five. This note points to the work, and the linked notes hold the
detail. Check the state of a file before relying on a line here.

## 2026-12-24, 15:45 (tab "App polish and bug fixes")
**Done (D-245):** the seven reasons tabs did not load, bot runs that survive a page reload, the Practice account from up to 89.8 s to about 3 s, two wrong figures (Bitcoin's day change, the stablecoin total),
Try again on every failed screen, layout fixes on every screen. Released together with round 21 and the daily plan tab's work (D-243).
**Done after it (D-246):** guards so these faults do not come back: GitHub runs the tests before any update or download, `make app-check` looks at the running app, two source tests, and the release check refuses private
paths. The Mac account name is out of every file and out of the history, so commit numbers from before 15:20 changed. Winter Shield and Snapback Shield no longer stop on whole-number volumes.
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

## 2026-12-24, 05:30 (tab "Quick UI changes")
**Next tab, start here:**
1. Released with D-240, after `make check` and the full tests on the final tree.
2. (Finished, D-239.) Question history on the Desk belongs to the tab "To-do list recall". Its place is the right column of the Desk (`desk-side` in `ui/src/views/DeskView.tsx`). That tab does the
   last `make ui-build`.
3. Round 21 and the rest of the to-do list belong to the tab "Round 21 strategy batch testing".
4. After any UI change run `ui/tests/look/cut-off.js` (its first lines say how): it finds bubbles and tips that are cut off. Rassam asked for this after one shipped.
5. Brain Atlas (D-238) is finished. All files of this tab are settled and built into the app on :8000 (06:05).
6. Checks at 06:00: 300 UI tests and the type check pass on the final UI files. `make test` passed (2,529) and `make check` passed, both started before the Atlas was finished.

**Rassam went through the screens and sent what looked wrong; all of it is fixed, in the app on :8000 and released with D-240** (D-237, D-238). Commit `5b27cc9`.
- **Desk:** the bots are low-polygon people in a log cabin, and act out the work (`ui/src/cabin/`, `ui/src/desk/Room.tsx`). A new bot needs a person in `cast.ts` and a seat in
  `cabin.ts`; without them it gets the plain `_generic` person.
- **Waits over about two seconds** use `ui/src/components/BotWait.tsx`. Pip has a microphone. The blank live picture, the black screen in World week, the hole beside the Brief headline
  and the crooked picks list in the IDX brief are fixed.
- **Not tried:** a real microphone (a computer voice worked), a live paid bot run in the new room (a pretend run worked), Windows.
- **Downloads:** the newest release on GitHub is `v2026.12.24`; `scripts/release_check.py` says whether its files match the code.
