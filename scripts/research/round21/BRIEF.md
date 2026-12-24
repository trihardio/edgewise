# Round 21: use what we know, and look where nobody looked (2026-12-24)

Rassam asked for "around 21 of testing the batch of strategies and everything else", to run while he sleeps. Same freedom as rounds 19 and 20: no cap on
versions or parameters, no pass bar, no banned family. Odd data, strange ideas, inversions, combinations, leverage, machine learning and options are
all welcome. Aim for returns that would change his account.

## What is different this time
- 43 books already trade on paper (25 from round 19, 18 from round 20). A twin of one of them adds nothing.
- **New use:** facts that failed as a strategy of their own but may work as a veto, an exit or a cheaper fill inside the books we have; and all books in one
  account, where opposite orders cancel and cost nothing.
- **New data and markets:** sources and countries no earlier round loaded. Each lab's mission names them.
- What was dropped, with the number that ended it: `vault/30-Research/2026-12-24 Round 20 dropped ideas.md` (216 ideas) and
  `2026-12-22 Strategies round 19.md` (162). Retry one only with something really new, and say what is new.

- **Do not spend trials on plain direction signals.** D-240 (this morning, three studies, each rebuilt by someone else) found no direction edge on any span from a day to
  three years for indexes, currencies, commodities, yields, IDX stocks or coins: trend, 5-year value, volatility, yield curve, VIX, IHSG trend, breadth, foreign buying,
  momentum rank, profit surprise, funding, premium, one at a time. Its test years are spent for those questions. Price ranges do hold up to 3 months (75% to 88%
  against 80% promised): `src/lemma/brief/horizons.py` can size positions and stops. Text: `vault/40-Backtests/2026-12-24 Forecasts from a day to three years.md`.

## What stays, because a wrong number makes no money
1. A signal uses only what was known at that moment. The fill comes after it, at a price that was really available.
2. Charge real costs: crypto perps 0.05% a side plus slippage (2 bps majors, 10 alts, 100 memecoins) and real funding; spot 0.10%; IDX 0.15% buy,
   0.25% sell, one tick a side, 100-share lots, limit-lock days cannot fill, no shorting; US ETF and stock 0.05% a side (small caps: the measured spread);
   other stock markets: their real tax, commission and lot size, with the source; leverage pays financing, shorts pay borrow. Include dead and delisted
   names, or say how much leaving them out flatters the result.
3. Count every version you try. Log them in `trials.csv`.
4. Leverage is allowed but is not an edge: show the same rule at 1x beside it, with drawdown and the chance of losing half.
5. Check a new data source by year before you trust it: flat bars, zero prices, jumps, missing names, and when each value was really published. Data that
   is revised later counts from its first publication, not from the date it describes.
6. Losing is a finding. Never dress it up.

## Traps that broke claims in round 20: check these in your own work before you claim anything
- **A file that exists is a signal.** Open-interest and long/short files of round 11 exist only for months a coin was in the top 100, plus the month before.
  Test whether merely having a value predicts the return.
- **A short that is resized for free hides ruin.** Simulate positions as they are really held and charge every resize. Coins rise 18-fold in a week.
- **Today's list of what can be shorted or bought** is not the list of that date.
- **An old price is not a fill.** Buy only on a bar that was printed after the signal.
- **Compare with the index including dividends**, at equal swings.
- **The hour of an event** is when the notice was readable, not when the thing it describes happens.
- **`R.npy` and `r.npy` are one file on this Mac:** the disk ignores capitals.
- Treasury bills are the bar for a quiet strategy. Several "wins" of round 20 paid less.

## How to judge without a pass bar
- **Rolling proof (main number):** each year, let your procedure choose rule and parameters from earlier years only, trade the next year, and chain those
  years. Everything you claim comes from this chain.
- **Fresh proof where it exists:** a market, venue, data source or date range no earlier round used.
- **Luck check:** random entries of the same exposure, and simple buy and hold at the same volatility.
- **An arbitrary start day is a hidden parameter** (a claim broke on this today): run a rule that acts every fifth session or once a month on every possible
  start day, and report the average, not the best.
- Report by calendar year, without the best year, at 2x costs, and with the number of independent days or events.
- **Sameness check:** `.venv/bin/python scripts/research/round21/same.py <your returns csv>` prints the correlation with every round 19 and 20 book. Above
  0.7 it is the same bet: say so, and say what it adds.
- **A change to an existing book** (veto, exit, fill, netting) is judged by the difference: the book with and without it on the same days, by year, at equal
  risk, against random changes of the same size. Name the book, and give the returns of the changed book.

## Tiers for the verdict
- **WIN:** rolling proof beats both luck checks and cash, positive at 2x costs, and positive without its best year.
- **MOONSHOT:** large rolling return, but one of those fails or the sample is thin. Worth a small paper account.
- **DEAD:** no.

## Practical
- Project root: `.`. Python: `.venv/bin/python` with `PYTHONPATH=src`. The package is `lemma`; older research
  code says `edgewise`, which still imports.
- Work only in `scripts/research/round21/<lab>/`. Do not edit `src/`, `config/`, `strategies/`, `tests/`, `vault/`, `ui/` or `data/portfolio/`; the lead wires
  winners. Paper ledgers and other rounds' folders are read-only. Never start a bot, `make agent`, or a place-order call, never touch port 8000, never commit.
- **8 GB Mac.** From the repo root, run anything heavy in the background as `.venv/bin/python scripts/heavy.py <command>`. Two big jobs run at once across all
  labs, the rest wait. A hook sends back a script that skips the queue; run it through the queue instead of looking for a way round.
- Your share of the queue is small, so keep jobs short: try an idea on a small slice first, load only the columns and dates you need, float32, vectorise,
  save intermediate results. Cut a long job into parts that do not depend on each other. Aim for about a minute a job; go longer only when the answer
  needs it. Never shorten a test in a way that makes its result less reliable.
- **Network.** Fetch any file over about 3 MB with `get(url, path)` from `scripts/research/round20/net.py`: one at a time across all labs, with a speed cap.
  Small requests: one at a time, no thread pools. Look for the data on disk first: `scripts/research/round16` to `round20` hold about 60 GB.
- **Keep `<lab>/NOTES.md` up to date as you go:** what is done, what was found with its number, what comes next. If your connection drops, another agent takes
  over from your folder. Save data files whole (write to a temporary name, then rename).
- Search before you build: `PYTHONPATH=src .venv/bin/python -m lemma recall "words"`, and the ledgers in `vault/30-Research/`.
- Free public data only: no accounts, payments, or getting round a block. **Read a site's robots.txt before the first scripted request**; when it closes the
  page to scripts, or the site refuses them, use another source, not a disguise. Name yourself `paper-research-reader` in a User-Agent; no personal
  details, no project name. Keep requests slow.
- Save big files as `.parquet` in `<lab>/data/`. Tool output above about 4 KB is cut: print short summaries.
- Kill weak ideas fast, then spend the time on the two or three best. Do not stop at the first null: change the angle.
- Hand back `<lab>/report.md` (one page: what you built, rolling yearly table, luck checks, sameness, what could break it, tier, and which free live source
  would feed it every day), the daily returns of each survivor as `<lab>/returns_<name>.csv` (`date,ret`, 1x, after costs), and runnable code.

## Moved labs (2026-12-24 07:13)
Rassam asked for everything at once. These seven labs moved to a separate swarm run: hourly_miner, index_options, physical_weekly, wildcard, reachable_asia, coin_calendar,
calendar_money. If your prompt gives you one of them and does **not** say that you belong to the swarm run, another agent already has the lab: touch no file, and answer at
once with summary "moved to the swarm run", trials 0 and empty lists. Every other lab and every reviewer: ignore this section.

## Deadline (Rassam, 2026-12-24): everything done by 16:00 local time at the latest, earlier if possible
Local time is what `date` prints on this Mac. Check it now and then.
- **Labs: hand in by 11:00.** From 10:15 start nothing new: finish the best one or two ideas, then report.md, returns files, trials.csv, answer. An idea without a finished
  rolling proof is not a survivor: put it under "next" with its number so far.
- **Reviews: at most 60 minutes, and none later than 14:00.** Rebuild the main number, the costs and the use of future data first. What you did not reach is NOT_CHECKED.
- **Portfolio: done by 14:00, its review by 14:30** (moved: the plan limit stopped everyone from about 10:00 to 11:50).
- Faster means fewer ideas, never a weaker test: no shortened samples, no skipped costs, no skipped luck check on what you claim.
