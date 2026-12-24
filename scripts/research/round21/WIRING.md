# Round 21: putting a reviewed strategy on paper

R = `.`. The full guide is `R/scripts/research/round19/WIRING.md`; read it first. The package is `lemma` now. What differs here:

- **The claim and the review:** `/private/tmp/claude-501/s/605100111118/scratchpad/all.json`, `labs.<lab>.survivors[]` (exact rule, code path) and `revs.<lab>[]` (verdict,
  corrected figures, warnings). Then `R/scripts/research/round21/review_<lab>/report.md` and the reviewer's code. Port the reviewed calculation, with the
  reviewer's corrections, unchanged. No new ideas, no tuning.
- **Files:** `R/src/lemma/forwardtest/<module>.py`, settings in `R/config/round21/`, tests in `R/tests/test_<module>.py`, small fixtures in `R/tests/fixtures/round21/`,
  a script that makes the yearly picks in `R/scripts/research/round21/wire_<module>.py`.
- **Good modules of round 20 to copy:** `big_money_lean.py`, `miner_all.py` (daily coin weights), `upgrade_fade.py` with `event_notices.py` (coin notices), `team_fund_exit.py`
  (stops), `tw_sales.py` (Taiwan), `idx_vote.py` (IDX), `us_shield.py` and round 21's `auction_clock.py`, `crowd_clock.py` (US). Reuse their loaders.
- **Picks:** trade the 2026 pick to the end of this year and the 2027 pick from January, both made with the reviewer's own procedure. A year without a pick stops with a clear error.
- **A changed version of a book that is already on paper** gets its own account and rule name beside the old one. Never edit the old book.
- **`tested`** = the reviewer's rebuilt numbers. `halt_pct` = 1.25 x his worst fall, at least 15. Tier as in the claim, or lower when the reviewer says so.
- **Late, missing or odd data raises an error** and the account retries. It is never read as zero, as "sold", or as "no event".
- **Never edit** shared files (`bot.py`, `books.py`, `stock_book.py`, `flow_book.py`, `round19.py`, `round20.py`, `round21.py`, `config/paper_books.yaml`), other books, `ui/`, `vault/`
  or `data/portfolio/`. Never start the bot, touch port 8000, run `make api-reload` or the full test suite, or commit. Other builders work beside you.
- Free public data only, no accounts. Read robots.txt before the first scripted request to a new site. User-Agent `paper-research-reader`.
- **8 GB Mac:** anything heavy goes through `.venv/bin/python scripts/heavy.py <command>` from R. Keep jobs under 1 GB and scratch files in your scratch folder, never in `R/data/`.
- **Time: hand in by 14:20 local time (`date`).** Judge in your first ten minutes whether it can run faithfully on free live data. If not, stop and say what is missing.
  If you will not make 14:20, hand back what exists and say what is unfinished; the lead leaves it off paper.

## Report back, short
Files; parity with numbers; what a dry run on today's real data holds and its next trade; seconds per tick; differences from the backtest; what is not checked; dated work (next
pick); and the `config/paper_books.yaml` entry: name, round 21, review, what, warning, years (by calendar year, from the reviewer's series), in plain words a friend would
understand. The warning gives the return to plan on, not the best one.
