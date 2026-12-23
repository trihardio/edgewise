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

## 2026-12-24, 02:35 (tab "Round 20 handoff")
**Done: round 20 is finished (D-233, D-234).** 17 labs, 25 claims, all rebuilt by a reviewer; eighteen strategies on paper and in the Strategy Tester. Results:
[[2026-12-23 Strategies round 20]]; 216 dropped ideas: [[2026-12-24 Round 20 dropped ideas]]; log: `scripts/research/round20/STATE.md`; how each module was built: `WIRING_NOTES.md` beside it.
Also a pop-up with a ding for the few top events (D-229) and three repairs in shared paper code (D-234).
**Look at these first:**
- **Discount Snapback, Winter Shield, Snapback Shield** wait for fund values of 22 December that never came. They should decide after the US close of 23 December (from about 10:00 WIB on the 24th).
- **Upgrade Fade and Prize Fade** lost the connection to Binance's notices once on their first evening and retry every 10 minutes. See that `error` is empty in `GET /api/paper-books`.
**Dated:** Quarter Opener decides between 30 December 17:45 WIB and 31 December 09:00 (IDX bot on Play, Mac awake). Taiwan Sales decides on 11 January from 16:00 WIB, before 08:00 the next day.
**Waits for Rassam:** a free api.data.gov key, if they want the Physical book (it earned about nothing since 2023, so there is no hurry). A contact address for Wikimedia would make Watched Winners
read twenty times faster; without one it works too.
**Not checked:** real fills in the new books; a match night of Kick-off Short; a month turn of Big Money Lean; Windows.

## 2026-12-23, 22:30 (tab "Creating a public GitHub repo")
**Released:** `61bc558` on main (D-225 to D-231), 2,410 tests passed. The repo is public. Then `8eb826a`, a repair to the Mac download. Current download: `v2026.12.23.2`, a `.dmg` with an install window (D-230). `v2026.12.23.1` has a broken Mac signature: do not link to it.
**Fixed:** the public Mac download closed itself after "Setting up"; the fix is in the new download only, because the in-app update does not replace `desktop/`.
**Done after the release, not committed:** plain words beside the Desk picture (D-232), built into `ui/dist` at 22:25. It can go into the next release.
**Checked 2026-12-24, 02:35:** the app on :8000 runs the new code and lists all 43 paper books. This tab stays open for the last check after round 20's release.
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

