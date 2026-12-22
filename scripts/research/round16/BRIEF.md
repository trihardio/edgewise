# Round 16: route C (written by the lead, 2026-12-22)

Repo: `.`. Python: `.venv/bin/python`. Owner: Rassam. Paper trading only.

## What Rassam asked (2026-12-22, his words, shortened)
"another round of improving all of the strategies, mostly crypto and Indonesian stocks ... For Indonesian stocks a lot
needs to be done, it's really looking rough: the forward testing is all red, stop loss after stop loss ... For crypto I
want big improvements, huge: 1, 2 or even 5% is bad ... a bigger win rate, or even a small win rate but a positive R,
would be great ... think of why you can't improve it, then find other ways: you can't do A because of B, then don't go
to B, use route C ... Do the impossible. Make me multiple actually good strategies ... use the theories in the app and
from the internet ... research very popular and profitable people in the trading space, not influencers ... check out
Powell Trades, his silver bullet on NASDAQ needs to be looked at and refined ... make the calls better, right now the
calls are terrible ... experiment with super low time frames: 1 minute, 10, 15, 30 minute trades ... refine them to at
least a grade B."

## The honest starting point
- 15 rounds are on record. Crypto: `vault/30-Research/Crypto research ledger.md` (Table A every family, Table C spent
  windows, List E open ideas, List F failure causes, round rows at the top). IDX: the memory of rounds 5-15 is in
  `vault/90-Decisions/Decision Log.md` and `vault/40-Backtests/`; an IDX ledger is being compiled this round at
  `vault/30-Research/IDX research ledger.md` (read it if it exists when you start).
- What killed almost everything: F4 costs against small moves, F1 the regime not the entry, F5 the edge fades after
  2024, F6 best-of-a-big-search is luck. Round 15 (2026-12-13, `scripts/research/round15/`) ran 154 versions on these
  terms and passed none.
- **So this round is built on route C: for each thing that failed, name the cause, then pick a route that does not
  pass through that cause.** Do not re-run a failed family with new parameters. Examples of a real route change:
  a market where the round trip is a small part of the move (index futures: round 15's LIT NQ had costs <= 10% of
  risk; crypto majors pay 0.14%, alts 0.30%); a payoff that does not need direction (the app's range forecasts hold
  72-79% while direction is a coin flip; the V36 condor passed on paper terms); the book, not the rule (which signals
  the bot takes, in which tape, at what size); the paper ledger itself as evidence of what the live calls get wrong.
- The live paper book on 2026-12-22 (lead's read of `data/portfolio/paper.json`, read-only):
  - IDX: 22 closed, -18.3R. VWAP Reclaim v3 0 wins of 8 (-8.45R), Opening Range Break v3 1 of 8 (-6.77R), the rest 6
    trades. All opened 2026-11-30..12-21 while IHSG fell 5,476 (12-01) to 5,061 (12-17). The 8 hourly v3 rules failed on
    history twice (rounds 13, 15) and scan by Rassam's choice (D-187). The bot takes every setup in every stock (D-193).
  - Crypto: 282 closed, -5.3R. Intraday level-limit shorts +29.7R (89, one crash week, stopped D-175); intraday limit
    longs -8.2R (113); ICT Sweep CISD POI -17R (47); every strategy trade since: 9 stops in 9.
- A faked pass is worse than none. Never loosen a gate, never pick on validation data, never hide a version.

## Fixed, unchanged from round 15 (read these sections in `scripts/research/round15/BRIEF.md`)
"Costs", "Method" (prereg + sha256 before results, no lookahead with a truncation test, two controls, 5,000-draw
day-clustered Monte Carlo, demo account at 1x and 2x costs, at most 40 versions and 3 finalists per workstream, prove
your simulator), "Pass rule for the paper route", "Already failed". Data list: its "Data on disk" section, plus
`data/cache/lit_amd/raw` (LSE Data 1m bars: NQ, ES, FX, 2017-26; loader and sanity in `scripts/research/lit_amd/`),
`data/cache/kaggle_ihsg` (IDX hourly 2020-23) and the Yahoo caches through `edgewise.data.market.load_ohlcv`.
IDX daily rules keep round 14's episode splits (`scripts/research/round14/BRIEF_COMMON.md`, `episodes.csv`) and its
regime label (`round14/regimes.py`). Index futures: design = before 2023-01-01, validation = 2023-01-01 on, per year
(read by LIT AMD for another rule; say so).
- IDX costs: `config/markets.yaml` fees, 100-share lots, tick table, 1 tick slippage (D-182). Long only.
- Index futures costs: as `scripts/research/lit_amd/lib.py` charges them (state the numbers in your report); also 2x.

## Grade B (his target, never a label)
Report every finalist's numbers against `config/risk.yaml -> backtest_gates` (100 trades, PF 1.3, drawdown 25%,
+0.15R, OOS/IS 0.5, 2x costs, Monte Carlo dd95 35%) and, where the trade list fits it, the official grade from
`src/edgewise/backtest/grade.py`. Show win rate beside the break-even win rate and trades a year. Say plainly which
finalists reach B on validation and which do not.

## Known traps (each cost a past round)
Same-month random entries are biased; index and coin lists must be as they were on each date; count days, not trades;
check the live scan can run what you tested; a cache can hold an API refusal sent as HTTP 200; Yahoo IDX daily opens
are off by more than a tick on 21-23% of days and the 09:00 bar volume is 0; count flat bars and zero opens by year
before trusting a source; pandas 3 `load_ohlcv` index is datetime64[s], never divide int64 by 10**9.

## Hard limits
Write only in your own folder under `scripts/research/round16/` (the IDX ledger scout also writes its one vault note).
Never edit `src/`, `strategies/`, `config/`, `tests/`, `ui/`, `data/portfolio/` or live logs. No state-changing git.
No `make agent`, no bot Play, no servers, no live scan CLI, no `make api-reload`. Free public data only, no logins, no
keys, no fake-browser retries on a site that refuses scripts. Do not spawn agents. At most 4 worker processes (three
workstreams share this Mac). Keep tool output under 4 KB a call: print summaries, write tables to files.

## Hand-back
`report.md` in your folder: verdict first; prereg and deviations; a table of every version (trades, days, win rate,
break-even win rate, mean R, PF, 1x and 2x, design and validation, per year, per regime); controls; Monte Carlo; demo
account; finalists with the EXACT rule (strategy YAML where the DSL can express it, else the Python function and what
the bot needs to run it, plus a reference trade list for a wiring test); the paper-route verdict and the grade-B read
per finalist; for each family that failed: the cause, in one line; what you could not test; data faults and bugs.
`changes.md`: the exact edits the lead should make, each with its measured effect and whether the evidence is
in-sample. Final message under 450 words: verdict, finalists with numbers, changes, faults.
