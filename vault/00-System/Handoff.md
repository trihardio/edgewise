---
type: system
tags: [system, handoff]
updated: 2026-12-23
source: claude
---
# Handoff

Where the last closed tab left off, for any new or running Claude tab. Written on Rassam's word "saveall"
([[Trigger Words]]). Newest first; keep the latest five. This note points to the work, and the linked notes hold the
detail. Check the state of a file before relying on a line here.

## 2026-12-23, night (tab "Trading terminal UI redesign")
**Done in this tab:** the red terminal look, 19 bots and subagents moved to Opus 5.6, and the Strategy Tester's load time (D-219).
Released in `539f313`, which the tab "Claude Opus 5.6 prompt updates" committed and pushed for all tabs. Rules: `ui/DESIGN.md`.
- The Tester's lists stay in memory until a source file changes (`src/edgewise/core/memo.py`). The first call after a server restart still
  takes about 3 to 5 seconds.

**In progress in another tab:** "New UI design feedback and fixes" holds all of `ui/` for Rassam's second round of feedback (card on
[[Dev Board]], Inbox). The colours and spacing in D-219 will change there. Start from its work, not from D-219.

**Not checked**
- The finish review of the redesign was not run, because the Mac was low on memory.
- The Mac and Windows downloads are still v2026.12.16. They need a new `make desktop-dist` or workflow run to get the red look.
- This tab ran no bot after the move to Opus. Opus uses more of the Claude plan per question; the difference was not measured.

**Open**
- The 25 round 19 paper accounts are on no screen (card on [[Dev Board]]). Proposed: a read-only panel in the Tester's Forward test tab,
  WIN and MOONSHOT apart, one line an account that opens into its positions, `tested` labelled as a backtest. Rassam has not answered.
- The lid sentence at `ui/src/screener/ForwardBot.tsx` line 266 is still wrong (card on [[Dev Board]]).

## 2026-12-23, early morning (tab "Claude Opus 5.6 prompt updates", round 19)
**Done in this tab:** round 19 from start to paper (D-220, D-221). Read [[2026-12-22 Strategies round 19]] first, then
`scripts/research/round19/STATE.md`.
- 25 strategies trade on paper: registry `src/edgewise/forwardtest/round19.py`, one module and one ledger each, own thread, 30 seconds apart.
- The 20 IDX near misses of the old bot are marked to close; they fill at the open of 23 December (09:00 WIB).
- Long bot prompts, READMEs, memory and global instructions are back. The Strategy Lab and the optimizer have six ground rules instead of limits.
- `quant/crossvenue.py` uses Polymarket's new price history; the old address answers 410.

**Not checked**
- The first shared run at 00:02 UTC (08:02 on this Mac): every daily crypto book trades then and they share one Binance limit. Look for `error` in
  `GET /api/forward-bot?market=crypto`, `books`.
- A real evening of the Insider Scorecard (about 700 SEC reads from 11:30 local), a real Friday of the options book (25 December, 12:00 UTC),
  a real 08:45 WIB top-up of the IDX event book, and whether the 20 closes filled.

**Open:** cards on [[Dev Board]], Inbox: the books on a screen, 1 January and 31 March, the faults the labs found.

## 2026-12-22, afternoon (tab "Trading strategy improvement and testing round", after round 18)
**Done in this tab:** Rassam's three decisions on round 18 (D-217), live in the app on :8000. **Nothing is committed.**
- Paper bots run with the lid shut while the Mac is fully awake (`bot.lid_closed()`).
- [[Crypto Trend Majors]] is on paper, unpassed: `src/edgewise/forwardtest/trend_book.py`, account `trend_book.json`, opened 16:32 at
  3.4% gross. Do not change its rule or stops: they are frozen in `scripts/research/round18/sleeves/FREEZE_trend.md`.
- 1R a trade is a target (`config/risk.yaml`, `targets`), shown per strategy in [[Strategy Grades]]. None hits it.
- The test suite no longer starts the live bots on the real paper files (`tests/conftest.py`). 2,119 tests pass.

**Half done**
- The overdue message in `ui/src/screener/ForwardBot.tsx` still states the old lid rule (found by the redesign tab, card on
  [[Dev Board]]). Fix the text, then rebuild the UI.

**Not checked**
- A bot check made with the lid shut. After the next one, look for a run time in `data/portfolio/forward-bot/state.json`.
- Whether earlier test runs placed bot trades in `data/portfolio/paper.json`.

**Open**
- The Flow Book and the trend book are on no screen; only `GET /api/forward-bot` shows them (card on [[Dev Board]]).
- Closest lead to 1R: the strongest tenth of v10's signals (+1.09R and +1.37R), about 10 trades a year and 13.2% a year alone.

**Waiting for Rassam** (cards on [[Dev Board]]): the IDX profit book F2 on paper, the shadow 4-hour-close stop, the two grading changes
in `scripts/research/round18/audit/`, and "release" for this work.

## 2026-12-22, evening (tab "Save keyword handoff")
Replaces this tab's 06:50 entry. Read the entries below for the trading and UI work: this tab did neither.

**Done in this tab:** the word "saveall" and this note (D-210); project memory (D-213): `src/edgewise/vault/recall.py`,
`tests/test_recall.py`, the `recall` command, `make memory`. Released in `ea19905`. After that release, and not committed: this
page's start copy now also lists the earlier handoffs, because four tabs saved on one day and only the newest was shown.

**Not checked**
- What a new chat really costs now. No chat has been opened since the change; about 80,000 tokens is an estimate (70,000 before
  reading anything, measured, plus about 9,000 for [[Start Here]]). Read it from the first calls of the next new chat.
- `recall` found 46 of 48 known answers. An overruled decision can still rank above the newer one, so read the dates.

**In progress in other tabs:** 21 changed or new files were uncommitted when this entry was written, all from D-217 (lid rule,
`trend_book.py`, 1R target). Leave them to their tab.

**Waiting for Rassam**
- Turn off the plugins `equity-research`, `earnings-reviewer` and `market-researcher` for this project? They were not used in any
  of its chats, and they load at the start of each. The saving was not measured. They stay on until he answers.
- Older calls from D-207, on [[Dev Board]] under Inbox: NQ noise-band and IDX C2-5 on paper, a Rp 1 bn floor for the IDX bot, the 8
  hourly IDX rules, wording for unfired rows, Forced-Flow Book sizing V32.
- [[Roadmap]]'s old ticks are still not updated.

## 2026-12-22, midday, checked again 16:50 (tab "Lemma app UI redesign")
**Done in this tab:** the whole UI redrawn and every bot prompt sharpened (D-216). Rules: `ui/DESIGN.md`; words: `ui/src/lib/glossary.ts`.
The live app on :8000 serves the new build. The Mac and Windows downloads do not have it: they need a new `make desktop-dist` or workflow run.
Released as commit `5527490`. This tab changed no code after it.

**Not checked**
- No bot was run after the prompt change. On the first real run, see whether the answer follows `agents/_desk/report.md`.
- On screen: the Desk's Stop button, News Desk, the World globe, the chart's drawing dialogs, the workflow map's editor.

**Open**
- The Quant screen's S&P 500 row (ES) had no prices on 2026-12-22, cause not found. `/api/atlas` once took 67 seconds.
- `ui/src/screener/ForwardBot.tsx` line 266 tells Rassam that overdue checks "wait while this Mac's lid is shut". Since D-217 that is
  true only while the Mac sleeps or dark-wakes. Correct the sentence, then `make ui-build`.
- `tests/test_screener_scan.py::test_empty_kind_says_why_and_points_to_the_other_kind` failed once in a full run on 2026-12-22, then
  passed alone and in the next full run. Cause not proven; round 18 was rewriting files at the time.

**Waiting for Rassam** (card on [[Dev Board]])
- Should the Research Analyst always run its full team? 8 of 12 saved answers skipped it. Each full run costs more.
- His verdict on the new look.
