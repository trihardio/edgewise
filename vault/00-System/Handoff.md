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

## 2026-12-23, 22:30 (tab "Desktop waiting visualization animations")
**Done (D-231):** the moving stage while a Desk bot works, in `ui/src/desk/Theatre.tsx` and `scenes.ts`; the coin search list no longer overlaps. Built into `ui/dist` at 22:14,
277 UI tests passed, one real News Desk run in the built app without errors. The web, book, quill and helper pictures have only been seen with made-up runs.
**Handed to the tab "Creating a public GitHub repo", on Rassam's word, after its release is out: raw code in the text beside the picture.** Rassam: "fix everything", so every kind of step, not only the one seen.
- **Seen in the real run:** a search in a data file showed the pattern `"(title|source|published|about)":` as its heading and lines such as `55: "published": 1798012570,` and `"about": true`.
  A command showed `$ .venv/bin/python -m lemma pack IDX:BBRI`.
- **Same cause, from reading the code, not seen yet:** the last 14 lines of a command's output, a JSON, YAML or Python file being read, `vault/x.md:14:` in front of a match, Markdown marks and
  frontmatter in notes and web pages, and the words the quill writes (`toWrite` in `Activity.tsx`) when the file is not prose.
- **Wanted:** what a friend can read. The headline and its source, a date instead of a long number, the note's name instead of its path, the heading in the words of `inWords`. Only the
  run's own text, nothing invented. When nothing readable is left, say so in a few words. The exact command and pattern stay in "Behind the scenes" (rule 16 of `ui/DESIGN.md`).
- **Where:** a pure function in `ui/src/desk/live.ts` with cases in `ui/tests/live.test.ts`, used by `StepView.tsx` and `Activity.tsx`. The raw text comes from `_output` in `src/lemma/core/claude_cli.py`.
- **Test without a paid run:** open the dev server, load the page's own copy of `src/desk/runs.ts` in the browser and call `update({ runs: [a made-up run], shown: its key })`. Then one real run, then `make ui-build` through `scripts/heavy.py`.
**Rassam on usage (23 December):** his Claude usage is unlimited now, so a live run to check a screen is fine; "just be mindful".
**Not committed:** all of it, until the release of that tab. The text fix comes after it and needs its own "release" from Rassam.

## 2026-12-23, 16:45 (tab "Round 20 scheduling and VS Code restart")
**Paused by Rassam:** weekly plan limit at 99%. Continue after the reset at 21:01. Rassam goes on in a **new tab** by typing "continue round 20".
The old tab has no timer any more. The new tab reads this entry and the end of `scripts/research/round20/STATE.md`, then starts without questions.
- **Two new asks from Rassam (23 December, 16:50), for the next tab, after the round goes on:**
  1. **A crypto strategy from the insider data.** Large wallets, exchange flows, smart money and token holders (the Insider screen, D-167: until now context only, no edge
     tested). Run it as an extra lab of round 20 with the same rules and review. Read the onchain lab first (`results/lab_onchain.journal.json`): coins leaving
     exchanges earned 10.1% a year in its test, not reviewed yet.
  2. **A pop-up with a ding for the really important things**, on any screen of the app, that stays 10 to 15 seconds. Examples he gave: "PPI in 10 minutes", "CPI in 10
     minutes", and something big in the insider data. The normal alerts exist already: this is only for the few top events, so keep the list short. Build on the
     existing alerts (`ui/src/components/Notifications.tsx`, event times in `src/lemma/events.py`), `ui/DESIGN.md` first. Sensible default: also a desktop notification when the app is not in front.
- **Rename finished (D-228):** the code is `src/lemma`; 2,348 tests passed. Undo copy in `~/edgewise-undo-2026-12-23/`.
- **Round 20, done (9 of 16 labs):** idx_regime, idx_links, idx_improve, statarb, carry, alpha_miner, crypto_regime, onchain, idx_ownership. Answers in
  `scripts/research/round20/results/` (`lab_*` and `review_*`, plus the workflow scripts).
- **Reviewed so far:** IDX Vote Book WEAKER (38.7% a year, worst fall 22.2%), Crash Net HOLDS (18.6%, 5.7%), Weekend Snapback WEAKER (21.4%, 13.1%, under six months of
  data), MSCI removals WEAKER (1% a year, not worth wiring). Small-coin carry WEAKER (16%, 5.6%), As-One Seller WEAKER (6.8%, 9.8%), Reverse carry BROKEN. Ignore `lab_us_arb_2`, `lab_macro_new_2` and `lab_wildcard_2`: empty answers from the move to the second run.
- **Left:** labs us_text, attention, asia_stocks, us_fundamentals, us_arb, macro_new, wildcard (each goes on from its folder and NOTES.md); reviews of alpha_miner,
  onchain, idx_ownership; the portfolio lab and its review; then wiring, `config/paper_books.yaml`, UI build, API reload, note, ledgers, Decision Log.
- **Half built, not registered, not live:** the paper modules for Crash Net, Weekend Snapback and IDX Vote Book in `src/lemma/forwardtest/`. Read and test them before use.
- **Learned:** weak Wi-Fi with the lid shut killed 12 labs, then 7 more. `scripts/heavy.py` now gives a place back when a job shrinks.
**Not committed:** all of it, and D-227. Waits for "release".

## 2026-12-23, morning (tab "Repo public visibility change")
**Done:** `v2026.12.23` published; then D-227: the mic for the Desk's bots, answers kept on disk, much less memory for the stock analysis, the waiting picture.
**Not committed:** all of D-227 (`core/voice.py`, `core/mapped.py`, `research/`, `ui/src/lib/keep.ts`, `ui/src/lib/voice.ts`, `ui/src/desk/`, `ui/src/brief/`). The voice library is
new in `pyproject.toml` and `desktop/constraints.txt`, so a downloaded app installs it with its next update.
**Next:** the "Round 20 scheduling and VS Code restart" tab moves `src/edgewise` to `src/lemma` (plan: [[Rename to Lemma]]), then round 20 starts.
**Live:** the UI is built and the API was reloaded with all of it. A stock not opened before took 4 to 10 s; the API held 509 MB after the reload.
**Not checked:** a real microphone in the desktop app, Windows, and the full test suite (only the related tests ran). The Strategy Tester's Flow Book v2 page
was checked in the running app; going back to an ordinary strategy after it was not.
**Waits for Rassam:** a commit of all this, and when the repo becomes public.

## 2026-12-23 (tab "MacBook Pro M3 RAM bottleneck")
**Next: round 20.** Rassam starts it soon. Read `scripts/research/round20/STATE.md` first: what he wants, what stays, how to keep it different from the
25 books on paper, and the memory rule for the labs. No lab has run yet.
- **Done here:** a queue for heavy jobs, `scripts/heavy.py`, with a hook in `.claude/settings.local.json` (D-224). The first version is pushed (`c32a87f`).
  The better one (small jobs give their place back, more ways of starting a script are caught) is on disk and active, not committed.
- The full test suite passes in a cloud session: 2,322 passed at `c32a87f`.

## 2026-12-23 (tab "Concise replies and reusable skills")
**Done in this tab:** working habits only, no app or trading code (D-225).
- Global `~/.claude/CLAUDE.md` has two new sections. Long dictated prompts get a short read-back before the work, and the third request of
  the same kind becomes a skill. Claude also picks skills, plugins and subagents itself, from a table of what Rassam tends to say.
- New skills: `/round` (`.claude/skills/round/`, the next strategy round) and `/progress` (`~/.claude/skills/progress/`, for "are you done", time
  left, tokens and cost).

**Not checked:** neither skill has run yet. The first real "do another round" and "are you done" are the test. Tabs that were open before
this may need a restart to load the new global rules. `~/.claude/` is outside this repo, so git does not back up those two files.

**Not committed:** `.claude/skills/round/` and the notes of this tab. They wait for "release". The IDX Recovery Leaders note in `vault/40-Backtests/`
is not from this tab.

**Waits for Rassam** (carried over from the entry of 2026-12-22, evening): turn off the plugins `equity-research`, `earnings-reviewer` and
`market-researcher` for this project? They load at the start of each chat. On 2026-12-23 he said to use all plugins freely, so they stay on
unless he says otherwise. The older D-207 calls are on [[Dev Board]] under Inbox.

## 2026-12-23, early morning (tab "New UI design feedback and fixes")
**Done in this tab:** Rassam's second round on the look (D-222) and self-updating downloads (D-223). The decisions list what changed and where.
Released in `6ba479c`, built into the app on :8000. GitHub published the first app update from it (15 MB); it was downloaded and checked from this Mac.

**Released since:** the fix to the seconds shown before an update is in `2d6eb64`, and `v2026.12.23` is published for Mac (Apple silicon, Intel)
and Windows. It is the first download with the updater in it.

- Start with `ui/DESIGN.md` rules 1, 4 and 15 before touching a screen, and `ui/src/lib/bot.ts` for the assistant's name.
- A stock's research file is `memo` in `GET /api/stock/analysis`; its text is in `src/lemma/research/memo.py`.

**Waits for Rassam**
- The GitHub repo is private, so only people with access and a `gh` login get app updates. A public repo that holds only the update
  archive would open it to everyone, but the archive contains the source code and the strategies.
- People on v2026.12.16 need to download `v2026.12.23` once; after that the app updates itself.
- Rassam plans to make the repo public, but not yet (said 2026-12-23). Do not change its visibility until he says so.

**Other tab:** "MacBook Pro M3 RAM bottleneck with multiple Claude agents" owns `scripts/heavy.py` and `tests/test_heavy.py`, unfinished at the time
of writing. Ask it, or read its notes, before committing them.

**Not checked:** the update on a real Windows PC, and Save as PDF inside the desktop app (checked in Chrome).

## 2026-12-23, night (tab "Trading terminal UI redesign")
**Done in this tab:** the red terminal look, 19 bots and subagents moved to Opus 5.6, and the Strategy Tester's load time (D-219).
Released in `539f313`, which the tab "Claude Opus 5.6 prompt updates" committed and pushed for all tabs. Rules: `ui/DESIGN.md`.
- The Tester's lists stay in memory until a source file changes (`src/lemma/core/memo.py`). The first call after a server restart still
  takes about 3 to 5 seconds.

**In progress in another tab:** "New UI design feedback and fixes" holds all of `ui/` for Rassam's second round of feedback (card on
[[Dev Board]], Inbox). The colours and spacing in D-219 will change there. Start from its work, not from D-219.

**Not checked**
- The finish review of the redesign was not run, because the Mac was low on memory.
- This tab ran no bot after the move to Opus. Opus uses more of the Claude plan per question; the difference was not measured.

**Open**
- The 25 round 19 paper accounts are on no screen (card on [[Dev Board]]). Proposed: a read-only panel in the Tester's Forward test tab,
  WIN and MOONSHOT apart, one line an account that opens into its positions, `tested` labelled as a backtest. Rassam has not answered.
- The lid sentence at `ui/src/screener/ForwardBot.tsx` line 266 is still wrong (card on [[Dev Board]]).

## 2026-12-23, early morning (tab "Claude Opus 5.6 prompt updates", round 19)
**Done in this tab:** round 19 from start to paper (D-220, D-221). Read [[2026-12-22 Strategies round 19]] first, then
`scripts/research/round19/STATE.md`.
- 25 strategies trade on paper: registry `src/lemma/forwardtest/round19.py`, one module and one ledger each, own thread, 30 seconds apart.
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
- [[Crypto Trend Majors]] is on paper, unpassed: `src/lemma/forwardtest/trend_book.py`, account `trend_book.json`, opened 16:32 at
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
