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

## 2026-12-24, 04:45 (tab "App status question")
**The Desk tab is redrawn, three small fixes are in, and the whole tree goes out with "release"** (D-235, with the Plan tab's D-236). Rassam is sharing
the app with friends, and said yes to new Mac and Windows downloads (tag `v2026.12.24`).
- **Desk:** `ui/src/views/DeskView.tsx`, `views/desk.css`, `ui/src/desk/{Ask,Team,Flows,MapView,MapNode}.tsx`, `flows.css`, `mapGeometry.ts`. Checked in
  the running app at three widths with sending blocked. **Not checked:** a live bot run in the new layout (the working and finished screens were seen
  with a saved answer).
- **Quant prices:** `quant/data.py` asks Yahoo twice; a row that stays empty leaves "No prices for ..." in `~/Library/Logs/edgewise-api.log`.
- **Settled by Rassam:** the 5% open-risk cap stays off on paper. The three finance plugins are off in this project.
- **Desktop storage move** (Edgewise to Lemma folder): tried on a Mac with a real Python environment, saved data and a later update included. Not on Windows.
- **Do first in the next chat:** the four US strategies that waited for data of 22 December, exactly as the entry below says. At 03:50 they still waited.
- **If a friend reports a problem:** the downloads are built by the workflow "Desktop downloads"; `scripts/release_check.py --after` says if the page and the update agree.

## 2026-12-24, 03:50 (tab "Round 20 handoff")
**Nothing is half done. Round 20 is finished and released** (D-233, D-234, commit `3274ea8`; this note in the commit after it). 17 labs, 25 claims, each rebuilt by a reviewer; eighteen
strategies on paper and in the Strategy Tester. Final tests: 2,521 passed, `make check` passed, 282 UI tests passed.

**If you continue from here, do this first:** look at the four US strategies that waited for data of 22 December.
1. When: after the evening data of the US session of 23 December, from about 10:00 WIB on the 24th. The Mac must have been awake.
2. How: `GET http://localhost:8000/api/paper-books`, field `error`. At 03:45 it said "only 0 of 21 funds have their 2026-12-22 NAV" for **Winter Shield, Snapback Shield and Discount Snapback**, and
   "Yahoo does not have the 2026-12-22 bars yet" for **Insider Scorecard**. All other 39 had none.
3. Good: `error` is empty, or names the evening of 23 December and clears later. The Shields then have orders, and Discount Snapback fills its 10 old ones.
4. Not good: the errors still name 22 December, or 0 funds have a NAV on the 23rd too. Then the source has changed, not only one day lost. Start at `us_discount.py` line 149 (reads prices and fund values;
   the Shields use it too) and `insider_score.py` line 233. Never guess a missing fund value.

**Dated work:**
| When | What |
|---|---|
| 30 December 17:45 WIB to 31 December 09:00 | Quarter Opener decides; IDX bot on Play, Mac awake. It buys on 4 January |
| 1 January 2027 | IDX price limits and the two yearly picks of round 19 (`scripts/research/round19/STATE.md`) |
| 11 January 16:00 WIB to 12 January 08:00 | Taiwan Sales decides, about two minutes with the Mac awake |
| February | first real trades of Kick-off Short are likely (Champions League knock-outs) |
| March | read the real trading costs of Filing Drift after the busy filing weeks: they decide whether it is any good |
| 31 March | refit the ML models |
| July 2027, January 2028 | Big Money Lean picks again; new yearly picks for most round 20 books |

**Where things are:** results [[2026-12-23 Strategies round 20]]; 216 dropped ideas [[2026-12-24 Round 20 dropped ideas]]; ideas for a next round at the end of the first note; log
`scripts/research/round20/STATE.md`; how each module was built and what it does differently from the test `scripts/research/round20/WIRING_NOTES.md`. A new book needs its module, a line in
`src/lemma/forwardtest/round20.py` and an entry in `config/paper_books.yaml`.
**Decided by Rassam:** no api.data.gov key ("ok skip it"), so the Physical book stays off. Do not ask again.
**Optional:** a contact address for Wikimedia would make Watched Winners read twenty times faster. It works without one.
**Not checked:** real fills in the new books; a match night of Kick-off Short; a month turn of Big Money Lean; Windows.
**Running outside this tab:** one `caffeinate` that keeps the Mac awake until 11:00 local time on the 24th and then ends by itself. A battery watcher and a timed look at 10:20 end with the tab.

## 2026-12-23, 22:30 (tab "Creating a public GitHub repo")
**Released:** `61bc558` on main (D-225 to D-231), 2,410 tests passed. The repo is public. Then `8eb826a`, a repair to the Mac download. Current download: `v2026.12.23.2`, a `.dmg` with an install window (D-230). `v2026.12.23.1` has a broken Mac signature: do not link to it.
**Fixed:** the public Mac download closed itself after "Setting up"; the fix is in the new download only, because the in-app update does not replace `desktop/`.
**Done after that release:** plain words beside the Desk picture (D-232). Released in `3274ea8`.
**Last check, 2026-12-24, 02:45:** `3274ea8` is on main. 2,521 tests passed on it, the in-app update offers it, the download links work, a scan of the commit found no keys or private files, and the app on :8000 lists all 43 paper books.
**Not checked:** a real Windows PC, an Intel Mac.

## 2026-12-23, 22:30 (tab "Desktop waiting visualization animations")
**Done (D-231):** the moving stage while a Desk bot works, in `ui/src/desk/Theatre.tsx` and `scenes.ts`; the coin search list no longer overlaps. Built into `ui/dist` at 22:14,
277 UI tests passed, one real News Desk run in the built app without errors. The web, book, quill and helper pictures have only been seen with made-up runs.
**Done by the tab "Creating a public GitHub repo" (D-232): raw code in the text beside the picture.** Rassam: "fix everything", so every kind of step, not only the one seen.
- **Seen in the real run:** a search in a data file showed the pattern `"(title|source|published|about)":` as its heading and lines such as `55: "published": 1798012570,` and `"about": true`.
  A command showed `$ .venv/bin/python -m lemma pack IDX:BBRI`.
- **Same cause, from reading the code, not seen yet:** the last 14 lines of a command's output, a JSON, YAML or Python file being read, `vault/x.md:14:` in front of a match, Markdown marks and
  frontmatter in notes and web pages, and the words the quill writes (`toWrite` in `Activity.tsx`) when the file is not prose.
- **Wanted:** what a friend can read. The headline and its source, a date instead of a long number, the note's name instead of its path, the heading in the words of `inWords`. Only the
  run's own text, nothing invented. When nothing readable is left, say so in a few words. The exact command and pattern stay in "Behind the scenes" (rule 16 of `ui/DESIGN.md`).
- **Where:** a pure function in `ui/src/desk/live.ts` with cases in `ui/tests/live.test.ts`, used by `StepView.tsx` and `Activity.tsx`. The raw text comes from `_output` in `src/lemma/core/claude_cli.py`.
- **Test without a paid run:** open the dev server, load the page's own copy of `src/desk/runs.ts` in the browser and call `update({ runs: [a made-up run], shown: its key })`. Then one real run, then `make ui-build` through `scripts/heavy.py`.
**Rassam on usage (23 December):** his Claude usage is unlimited now, so a live run to check a screen is fine; "just be mindful".
**Released:** in `61bc558`; the text fix (D-232) in `3274ea8`.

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
**Released:** the rename and D-227 in `61bc558`; the rest of round 20 in `3274ea8`.
