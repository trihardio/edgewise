# Round 21 state (lead)

**Prepared on 2026-12-24 at 05:38, not started.** Lead: the tab "Round 21 strategy batch testing". Another tab can take over from this file.

## What Rassam asked (2026-12-24, before going to sleep)
- Finish the to-do list first: (1) market predictions, (2) stock and coin predictions, (3) history of questions to the Desk bots. Then run round 21.
- "Do that shit yourself", ask nothing, decide alone. At the end: saveall, then release (his own words in this tab: "When you're done, save all, release as usual").
- The Wi-Fi probably resets at 06:00. No agents or downloads around that time.

## Who does what
- Item 3: tab "To-do list recall". Items 1 and 2: tab "To-do list items 1 and 2", after item 3. Atlas and Desk pictures: tab "Quick UI changes review".
  **Changed on 2026-12-24, about 05:52 (Rassam, in the tab "To-do list items 1 and 2"):** when items 3, 1 and 2 are done, that tab does saveall and a release for the
  whole tree, then messages this one, and round 21 starts. Round 21 gets its own release at the end, by this tab. Until that message this tab commits nothing.

## Start
1. Wait for the message "released" from "To-do list items 1 and 2". Check `git status`, the plan limit, the charger and the network. `caffeinate -is` runs in this tab.
2. Start `results/round21_labs.js` twice side by side, `args: {only: [8 lab ids], slots: 5}`: ten agents at once, a reviewer for every claimed win. Then
   `results/round21_portfolio.js` with `args: {alive: [reviewed survivors]}`. Rassam asked for more speed and better output (relayed by the tab "To-do list items 1 and 2" on 2026-12-24): the labs
   get `DATA.md`, an index of all data on disk (`index_data.py`). If the heavy queue backs up as on 23 December, lower the slots, do not go round the queue.
3. If the tab dies: each lab goes on from its folder and NOTES.md. In a new tab, start the script again with only the open labs.

## After the workflow
1. Save the results as `labs.json`, `survivors.json` and `results/`.
2. Put on paper what HOLDS, or is WEAKER with a return clearly above Treasury bills after costs. Each on its own account, as in `../round19/WIRING.md`
   (package name `lemma`, module list `src/lemma/forwardtest/round21.py`, entries in `config/paper_books.yaml`). Vetoes and cheaper fills change a book that is
   already being measured on paper: run the changed book beside the old one, never in place of it.
3. `tests/test_books.py`, `scripts/heavy.py make ui-build`, `make api-reload`, look at the Strategy Tester in the app.
4. Round note, both ledgers, dropped ideas, Decision Log (check the top number first), Dev Board.
5. Full `make check` and `make test`, saveall, release, `release_check.py --after`.

## Choices made for Rassam
- Paper: he did not name it for this round. Survivors go on paper as in rounds 19 and 20, because it costs nothing and is easy to undo.
- Same size as rounds 19 and 20: 16 labs, but ten agents at once instead of five.

## Log
- 2026-12-24 05:38: brief, sameness check (`same.py`, rounds 19 and 20) and workflow script written. Waiting for items 1 to 3.
- 2026-12-24 06:12: the Wi-Fi reset came as Rassam said: failed checks between 05:57 and 06:02, steady since. Battery 83%, charging. Still waiting for item 3, items 1 and 2, and the first release.
- 2026-12-24 06:16: item 3 finished (D-239; 2,534 backend and 305 UI tests passed in its tab). "To-do list items 1 and 2" was told it is next.
