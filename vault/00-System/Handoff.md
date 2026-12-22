---
type: system
tags: [system, handoff]
updated: 2026-12-22
source: claude
---
# Handoff

Where the last closed tab left off, for any new or running Claude tab. Written on Rassam's word "saveall"
([[Trigger Words]]). Newest first; keep the latest five. This note points to the work, and the linked notes hold the
detail. Check the state of a file before relying on a line here.

## 2026-12-22, midday (tab "Lemma app UI redesign")
**Done in this tab:** the whole UI redrawn and every bot prompt sharpened (D-216). Rules: `ui/DESIGN.md`; words: `ui/src/lib/glossary.ts`.
The live app on :8000 serves the new build. The Mac and Windows downloads do not have it: they need a new `make desktop-dist` or workflow run.

**Not checked**
- No bot was run after the prompt change. On the first real run, see whether the answer follows `agents/_desk/report.md`.
- On screen: the Desk's Stop button, News Desk, the World globe, the chart's drawing dialogs, the workflow map's editor.

**Open**
- The Quant screen's S&P 500 row (ES) had no prices on 2026-12-22, cause not found. `/api/atlas` once took 67 seconds.

**Waiting for Rassam** (card on [[Dev Board]])
- Should the Research Analyst always run its full team? 8 of 12 saved answers skipped it. Each full run costs more.
- His verdict on the new look.

## 2026-12-22, noon (tab "Trading strategy improvement and testing round", round 18)
**Done in this tab:** round 18, closed (D-215). Results: [[2026-12-22 Strategies round 18]]; lab files and `STATE.md` in
`scripts/research/round18/`.
- No new strategy passes and no bot changed. Backtest and grade bugs fixed, 26 IDX batches rerun, hourly forecast log stamped.

**Half done**
- The Flow Book had not rebalanced by 11:15 on 2026-12-22 (due 08:02 local): the lid was shut. Check `days` in
  `data/portfolio/forward-bot/flow_book.json`.

**Waiting for Rassam** (cards on [[Dev Board]])
- Paper bots with the lid shut while the Mac is awake? Recommended: yes.
- Trend on majors on paper beside the Flow Book, unpassed? Recommended: yes, with its rule and stop rule frozen first.
- The IDX profit book F2 on paper, the shadow 4-hour-close stop, the two grading changes, and 1R as target or gate.

## 2026-12-22, 10:46 (tab "Model identity question", round 17)
**Done in this tab:** round 17, closed (D-208, D-209, D-211, D-212, D-214). Results: [[2026-12-22 Strategies round 17]].
- **On paper:** the [[Crypto Flow Book]] (`src/edgewise/forwardtest/flow_book.py`, own 100,000 USDT ledger), opened 2026-12-21
  22:43 UTC with 80 positions.
- **Bots:** only strategies that passed and deliberate paper tests (`proven_only`). No limit plans, no near-misses. The
  new-listing short keeps its 1R exit.
- **Labs** (`scripts/research/round17/`): `hit/` fails; `gap/` one small pass; `idx_hit/` one fail and one narrow pass; `venue/`
  fails. The lead recounted each headline from the raw trades. Their unseen windows are spent.

**Half done**
- **The Flow Book's daily rebalance has not been seen yet.** It was due 00:02 UTC on 2026-12-22 and waited because the lid was shut.
  Check `days` in `data/portfolio/forward-bot/flow_book.json` once the lid is open.
- The IDX market dip rule (B) needs an independent review before paper. Start at `idx_hit/report.md` (card on [[Dev Board]]).

**In progress in another tab** ("Trading strategy improvement and testing round")
- Round 18, `scripts/research/round18/`, with its own `STATE.md`. It runs a blind review of the crash-gap inventory. Its folder was
  left out of this release.

**Waiting for Rassam** (cards on [[Dev Board]])
- Should the paper bots run with the Mac's lid shut while it is fully awake? Today they wait.
- IDX calm breakout (A) on paper although it failed its drawdown limit? Recommended: no.

## 2026-12-22, 06:50 (tab "Save keyword handoff")
**Done in this tab:** the word "saveall" and this note (D-210); project memory (D-213):
`src/edgewise/vault/recall.py`, `tests/test_recall.py`, the `recall` command and `make memory`. No screen or trading code
was touched.

**State of the project**
- `main` is at `f641473` and level with `origin/main`. 58 changed or new files were uncommitted before this save, from
  D-204 to D-209 and rounds 16 and 17. Committing waits for Rassam's "release".
- Paper bots: the IDX bot no longer buys near-misses (D-206), so it places nothing until a setup fires. The crypto bot
  runs the Flow Book (D-208) and takes no new limit plans (D-209). Since D-211 both bots trade only strategies that
  passed, and the leftover limit and near-miss orders are cancelled.

**Was in progress in another tab** ("Model identity question"; finished, see the entry above)
- Rassam's ask of 2026-12-22: strategies with a win rate above 65%, not faked, that still make money, with few
  confluences. That tab set the test as years the rule never saw, after costs. First results: funding carry fails; the listing
  short reaches 70.8% with an earlier exit at half the profit ([[2026-12-22 Strategies round 17]]). Three labs still run.
- Its files are in `scripts/research/round17/`: `STATE.md`, `hit/`, `gap/`, `venue/` (crypto) and `idx_hit/` (IDX). Do not start the same
  work in a second tab while it runs.

**Unfinished**
- Round 16 phase 2 on crypto: the listing short's final read is done (round 17: the untuned rule holds, tuning fails). The
  noise-band candidate loses on its own design data and was not read further.
- [[Roadmap]] has a dated state note since D-213; its old ticks are still not updated (card on [[Dev Board]]).

**Waiting for Rassam** (D-207, details on [[Dev Board]] under Inbox)
- NQ noise-band momentum and IDX C2-5 on paper as unpassed tests.
- A Rp 1 bn a day floor for the IDX bot, and whether the 8 hourly IDX rules keep scanning.
- "Setting up, not a trade" on unfired rows, and no Paper button on watch-only rows.
- Forced-Flow Book sizing V32, once the V36 condor's paper record reaches its promotion line.
