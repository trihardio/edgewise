---
name: round
description: Run the next strategy round for Lemma. Use when Rassam says "do another round", "round 20", "improve all of the strategies", "make new strategies" or "another batch of tests". Not for a backtest of one strategy (use backtest).
---

A round looks for strategies that earn after costs, across many labs at once. `CLAUDE.md` holds the ground rules.

**Six habits for every round** (Rassam, 2026-12-25, D-251). Defaults that steer the work, not bars an idea must clear. Copy them into
`BRIEF.md`, because the labs do not read this file. Themes and leads: `vault/30-Research/2026-12-25 Map of the next rounds.md`.
- **Whole account first:** judge a strategy by what it adds to the portfolio that already runs, not by its own return.
- **Costs before new ideas:** first look for cheaper trading in the books that run, and show every result at double costs too.
- **Replay paper first:** run the paper days through the backtest before any lab starts, and explain late, missed or worse fills.
- **Pass and drop rules in advance:** write down, before an account goes on paper, what result keeps it and what ends it, and when.
  With many accounts some look great by luck. Fills show a fault within weeks; profit takes years to prove.
- **Check shared data before the labs start:** dead companies and coins included, by year. One gap flatters every lab that uses it.
- **Average all versions** instead of picking one each January. Pick one only when a test shows it does better.

1. **Read what the last round left:** the newest `scripts/research/round*/STATE.md` and `BRIEF.md`, the newest round note and
   both ledgers in `vault/30-Research/`, and the paper accounts in `data/portfolio/` (read only). Compare paper with backtest:
   that gap is the first thing to explain.
2. **List his asks for this round** (markets, timeframes, win rate, R:R, end time, models). His targets steer the search. They
   never bend a number: if a target was missed, report the real figure.
3. **Say what is different this time** in two or three lines: new data, a new use or a new market. He has been let down by rounds
   that repeat the last one with other settings.
4. **Set up** `scripts/research/round<N>/` with `BRIEF.md` and `STATE.md`, modelled on round 19. Reuse earlier loaders and
   simulators. Give each lab its own folder.
5. **Say the size in one line** (labs, reviewers, models), then start. Asking for a round is the go for its subagents. Heavy jobs go
   through `scripts/heavy.py`. Keep `STATE.md` current so another tab can take over.
6. **Review every claimed win** with an agent that did not build it. Label each HOLDS, WEAKER (with the corrected number) or BROKEN.
7. **Report in plain words:** a table of the survivors with yearly return after costs, drawdown, win rate, average R and number of
   independent days, then what failed and why, then what to try next.
8. **Write it down:** the round note, the ledgers with the failures included, and the Decision Log.
9. **Paper:** wire survivors when he asked for it in this round, each on its own account as in round 19's `WIRING.md`. Otherwise
   end the report by asking. Committing and pushing still need his "release".
10. **Show it in the app.** A round is not finished until everything new is on screen (Rassam, 2026-12-23). Put a graded
    `strategies/*.yaml` file or a `config/paper_books.yaml` entry behind each new strategy, grade what has no grade, and run
    `tests/test_books.py` (it fails when a `forwardtest/round<N>.py` strategy has no entry). Then, every time and without
    asking, run `.venv/bin/python scripts/heavy.py make ui-build` and `make api-reload`, and look at the Strategy Tester in the running
    app before reporting. If another tab has unfinished edits in `ui/` or `src/`, agree with it who builds, and see it through.
