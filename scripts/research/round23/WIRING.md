# Round 23: wiring the reviewed results (lead, 2026-12-25)

R = the project folder. Read first: `R/CLAUDE.md`, `../round19/WIRING.md` (the full guide), `../round21/WIRING.md` and `../round22/WIRING.md` (what changed since). They hold, except:

- **The claim and the review:** `survivors.json` (verdict, reviewer's numbers, returns file) and `results/all_final.json` (exact rule, code path, the reviewer's reasons and warnings), then
  `<lab>/report.md` and `review_<lab>/report.md`. Port the reviewed calculation with the reviewer's corrections. No new ideas, no tuning.
- **Files:** module in `R/src/lemma/forwardtest/`, settings in `R/config/round23/`, test in `R/tests/test_<module>.py`, fixtures under 500 KB in `R/tests/fixtures/round23/`, a script that makes yearly
  picks in `R/scripts/research/round23/wire_<module>.py`. Nothing in `src/` imports from `scripts/` or reads the lab folders at run time.
- **A changed version of a book on paper** gets its own rule name and account beside the old one. A plain bug in an old book is repaired in place: its ledger must load unchanged.
- `tested` = the reviewer's rebuilt numbers. `halt_pct` = 1.25 x his worst fall, at least 15. The warning gives the return to plan on, not the best one.
- **Tests cannot reach the internet.** Each test brings its own small data and stays under 20 seconds.
- **Only edit the files named in your task.** The lead alone edits `books.py`, `bot.py`, `round19.py` to `round23.py`, `config/paper_books.yaml`, `tests/test_books.py`, `vault/`, `CLAUDE.md`.
  If you need a change there, report it. Other builders work beside you in this folder. **Your work ends at 13:50 local time: run `date`.**
- **Never:** write in `R/data/portfolio/`, start the bot, touch port 8000, run `make api-reload`, `make ui-build` or the full test suite, commit, stash, reset or switch branches.
- The repo is public: no home-folder path, account name or key in any file. Paths start from the project folder.
- **8 GB Mac:** heavy jobs through `.venv/bin/python scripts/heavy.py <command>`, under 1 GB each. The round's portfolio run uses the same queue. Load only the columns and dates you need.
  A check or parity script should finish in about a minute; run parts that do not depend on each other at the same time.
- Free public data, robots.txt first on a new site, User-Agent `paper-research-reader`. Never write in `<lab>/` or `review_<lab>/`; scratch files go in your scratch folder.
- Dates: local time is GMT+8. 25 December is a holiday: US and Indonesian exchanges are closed, crypto trades. A dry run uses the last real session.
- If it cannot run faithfully on free live data, stop and say what is missing. Do not fake a feed.

## Report back, short
Files changed; parity with numbers; what a dry run on real data holds and its next trade; seconds per tick; differences from the backtest; what you did not check; dated work. For each new account the
`config/paper_books.yaml` entry as YAML: name, round 23, review, what, warning, years (by calendar year, from the reviewer's series), in words a friend would understand.
