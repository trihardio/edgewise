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

## 2026-12-25, 20:50 (tab "Round 23 3 p.m. deadline")
**Nothing is half done.** Rassam gave the word "release" at 20:45, so this entry ships with the round. Round 23 ran from 07:22: 16 labs, 26 claims, all reviewed (15 held, 11 weaker). Results: [[2026-12-25 Strategies round 23]], choices: D-252, log: `scripts/research/round23/STATE.md`.
- **Done:** nine new paper accounts and "The Whole Plan" (adds six of them up, places no orders), a pass line and a drop line on every account, a warning beside IDX stocks with weak quarterly earnings, and repairs to accounts
  that traded late or could not book a day.
- **Changed for tests:** a test of a paper account must patch `bot.DIR` and its cache folder. Once an account is live, the running app holds the same lock and files.
**Next tab, start here:** between 1 and 4 January 2027 run `wire_fix_clock.py` and `wire_small_coin_carry_five.py` (`days`, then `picks`) in `scripts/research/round23/`, set new shares in
`config/round23/whole_plan.json`, and reload the app.
**Not checked:** a real broker's margin for small companies, real opening fills, and the new stock accounts on their first live session (Monday 28 December).
**Known:** Leveraged Engines A and B show about $122 and $70 too much until that session. The LSE Data allowance is used up until 08:00 on 26 December.
**Running:** nothing from this tab.
**Waits for Rassam:** should a paper account that hits its stop keep running, marked "no real money"? And whether to cut the paper menu to about 30 accounts.

## 2026-12-25, 07:20 (tab "Rounds 20-22 results and improvements")
**Nothing is half done.** This tab answered questions and wrote notes; it changed no app code.
- **Done:** the results of rounds 20 to 22 told to Rassam, a map of what future rounds could do better ([[2026-12-25 Map of the next rounds]]), and six habits at the top of the `round` skill (D-251).
- **Done:** videos of every loading and waiting animation, in `Lemma animations` in Rassam's Movies folder, not in the repo.
**Next tab, start here:** when Rassam asks for round 23, the `round` skill leads the way. The habits are approved, the themes for rounds 23 to 26 are only a proposal, and nobody has started recording the data the map lists.
**Not checked:** the habits have not been used in a round yet.
**Other tabs:** "Work week brief written pieces" is fixing how bar replay starts and then releases the whole tree. "Coordinating parallel Claude tabs cleanup" tidies up after the others.
**Running:** nothing from this tab.
**Waits for Rassam:** whether the themes for rounds 23 to 26 are the right ones.

## 2026-12-25, 07:30 (tab "Work week brief written pieces")
**Nothing is half done.** Everything this tab built is released: commits `f41d1611` (D-249, D-250) and `9c3e6bd7` (bar replay starts wherever he presses, also on a drawn line; the round habits of D-251). Rebuilt into the app at 07:19. The running app has the same code; 68 paper accounts, none with an error.
- **Done (D-249):** opening Brief > World week writes the thesis of the newest finished week by itself. The mic hears tickers and shows the words while he talks. The Insider's neural core moves.
- **Done (D-250):** all 112 strategies in every drop-down, with search; a picture while the scan runs; about forty faults from two hunts through every screen and two reviews.
**Next tab, start here:**
1. **The first thesis that starts by itself is still to come.** The one of 2026-W51 was started by this tab. The week of 25 December ends at 17:00 New York, 06:00 local on 26 December. When Rassam opens World week after that, the
   page builds the report, then ten bots write for about 12 minutes. Look at it then: one run only, saved as `vault/30-Research/World Week/2026-W52 World week.md`, and shown on the page.
2. Two open lines from this tab are in the Inbox of the [[Dev Board]]: chart tools nobody has searched yet, and the IDX's closed days of 2028.
**Good to know:** a quantity from `risk.plan` is in price units (ounces, not contracts), and the paper accounts multiply it by price moves, so never turn it into contracts there. Read a typed number with `typedNumber`
(`ui/src/lib/format.ts`) and say a size with `sizeWords` (`ui/src/lib/size.ts`). Exchange holidays are in `ui/src/lib/hours.ts`, for the screens only: the bots do not read them.
**Not checked:** his own voice and microphone, the installed desktop app, Windows. Stock analyses saved before 25 December keep the old words until they are refreshed.
**Running:** nothing from this tab.
**Waits for Rassam:** nothing.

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

