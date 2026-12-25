# Round 23: keep more of what is earned, and bets unlike the ones we own (2026-12-25)

Rassam's words: "the performance needs to be better and everything else needs to be better also", "I want this round to be like super improved, and just a lot of
improvements, a lot of just everything else improved by 100 times", "swarm everything". Deadline 15:00 local time today, no matter what.

Same freedom as rounds 19 to 22: no cap on versions or parameters, no pass bar, no banned family. "100 times" steers the search. It never bends a number.

## What is different this time
- **The whole account is the judge.** Round 22 tested 16 new books against the portfolio and 2 added anything. A result counts by what it adds to these six books at the same bad-case fall: Flow Book v2 with
  the list, both lean accounts in one, IDX Vote Book sooner, IDX Neural Three on five weekdays, US Leveraged Engine A, US Filing Drift on fresh news, hedged.
- **Numbers to beat** (`../round22/portfolio/report.md` and its `review.md`): plan 13.0 / 17.6 / 19.5% a year (steady, aggressive, moonshot), bad-case fall 25 / 35 / 39%. At double costs the lab's plan was
  7.1 / 9.7 / 10.5%, so costs weigh close to half of it.
- **Cheaper trading and smaller crash losses come before new ideas.** New ideas are only wanted where they are unlike everything we own.

## Six habits (Rassam, D-251): defaults, not bars
1. Whole account first: judge by what a strategy adds to the portfolio that runs, not by its own return.
2. Costs before new ideas: look for cheaper trading first, and show every result at double costs too.
3. Replay paper first: lab paper_gap_2 does it for everyone and writes what it finds in its NOTES.md.
4. Pass and drop rules in advance: with every survivor, hand in the result that keeps it on paper, the one that ends it, and when.
5. Check shared data before use, dead names included, by year.
6. Average all versions in one account instead of picking one each January, unless a test shows that a pick does better.

## Time (local, what `date` prints on this Mac). Run `date` often.
- **Labs hand in by 11:15.** Hand in earlier when you have your answer. At 10:45 stop starting new ideas, write the report, and put the rest under "next" with its number so far.
- Reviews end by 12:45, the portfolio by 13:50, everything is in the app by 14:45. Nothing moves later. An unfinished idea is not a claim.
- **Claim at most three results**, the best ones. A claim that nobody has time to review does not go on paper.
- Depth over width: one question answered properly beats ten touched.
- The plan limit can cut you off without a warning: keep NOTES.md current after every result.
- LSE Data: 12.5 million rows a day for all labs together, reset at 08:00 local. Lab nq_shares may use 5 million, us_desk 3 million, everyone else stays under 500,000.
- US and Indonesian exchanges are closed today. Crypto trades.

## Read before you start (your subject only)
`../round22/results/next.md` (127 leads), `../round22/results/faults.md` (128 faults), `../round22/results/dropped.md` (239 dead ideas), and the report of the round 22 lab nearest to yours.

## Two more traps, found late in round 22
- **The US small-company table lacks dead companies before 2024** at a daily price. Use the repaired one of `../round22/review_us_dead/` (`build.py`). It cost Filing Drift 4 points a year.
- **IDX sales at Yahoo's open are 0.40% too high in 2020-24.** Sell at the day's average price there, or say so.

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

## Traps that broke claims in rounds 20 to 22: check these in your own work before you claim anything
- **A file that exists is a signal.** Open-interest and long/short files of round 11 exist only for months a coin was in the top 100, plus the month before.
  Test whether merely having a value predicts the return.
- **A short that is resized for free hides ruin.** Simulate positions as they are really held and charge every resize. Coins rise 18-fold in a week.
- **Today's list of what can be shorted or bought** is not the list of that date.
- **An old price is not a fill.** Buy only on a bar that was printed after the signal.
- **Compare with the index including dividends**, at equal swings.
- **The hour of an event** is when the notice was readable, not when the thing it describes happens.
- **`R.npy` and `r.npy` are one file on this Mac:** the disk ignores capitals.
- **Returns glued together from two simulators** show the change of simulator, not of the rule: a list that added 2.0 points a year looked like 4.8. Old and new run in one simulator.
- **Yahoo's open of a US stock is the first trade, not the opening auction** (lab ndx_stocks_in_play, 24 December 18:00, not reviewed yet). The auction prints about a second later and can be far off:
  FLNC on 8 July 2026 14.66 in the bar, 15.04 in the auction. A book that buys at the open must be tested at the auction price or some minutes later, before it is claimed.
- **The mean of many versions is not an account.** Averaging the daily returns of N separate pots assumes that every pot is refilled to equal size each night. Venue Fade "earned" 10.7% on 27 October 2026
  because four nearly empty pots gained 200 to 325%; in one account the year makes 27.1% instead of 37.4. Add up the positions of all versions in one account instead.
- **A download still running while the final job runs:** a lab reported "all months in" with 95 of 167. Print the number of months, days and names in the final output; reviewers check it.
- Treasury bills are the bar for a quiet strategy. Several "wins" of round 20 paid less.

## How to judge without a pass bar
- **Rolling proof (main number):** each year, let your procedure choose rule and parameters from earlier years only, trade the next year, and chain those
  years. Everything you claim comes from this chain.
- **Fresh proof where it exists:** a market, venue, data source or date range no earlier round used.
- **Luck check:** random entries of the same exposure, and simple buy and hold at the same volatility.
- **An arbitrary start day is a hidden parameter** (a claim broke on this today): run a rule that acts every fifth session or once a month on every possible
  start day, and report the average, not the best.
- Report by calendar year, without the best year, at 2x costs, and with the number of independent days or events.
- **Sameness check:** `.venv/bin/python scripts/research/round23/same.py <your returns csv>` prints the correlation with every book of rounds 19 to 22. Above
  0.7 it is the same bet: say so, and say what it adds.
- **A change to an existing book** (veto, exit, fill, netting) is judged by the difference: the book with and without it on the same days, by year, at equal
  risk, against random changes of the same size. Name the book, and give the returns of the changed book.

## Tiers for the verdict
- **WIN:** rolling proof beats both luck checks and cash, positive at 2x costs, and positive without its best year.
- **MOONSHOT:** large rolling return, but one of those fails or the sample is thin. Worth a small paper account.
- **DEAD:** no.

## Practical
- Project root: what `git rev-parse --show-toplevel` prints. Python: `.venv/bin/python` with `PYTHONPATH=src`. The package is `lemma`; older research
  code says `edgewise`, which still imports.
- Work only in `scripts/research/round23/<lab>/`. Do not edit `src/`, `config/`, `strategies/`, `tests/`, `vault/`, `ui/` or `data/portfolio/`; the lead wires
  winners. Paper ledgers and other rounds' folders are read-only. Never start a bot, `make agent`, or a place-order call, never touch port 8000, never commit.
- **Keep every job under about 1 GB of memory.** One of 3.7 GB had the whole Mac swapping.
- **8 GB Mac.** From the repo root, run anything heavy in the background as `.venv/bin/python scripts/heavy.py <command>`. Two big jobs run at once across all
  labs, the rest wait. A hook sends back a script that skips the queue; run it through the queue instead of looking for a way round.
- Your share of the queue is small, so keep jobs short: try an idea on a small slice first, load only the columns and dates you need, float32, vectorise,
  save intermediate results. Cut a long job into parts that do not depend on each other. Aim for about a minute a job; go longer only when the answer
  needs it. Never shorten a test in a way that makes its result less reliable.
- **Network.** Fetch any file over about 3 MB with `get(url, path)` from `scripts/research/round20/net.py`: one at a time across all labs, with a speed cap.
  Small requests: one at a time, no thread pools. Look for the data on disk first: `scripts/research/round16` to `round22` hold about 60 GB.
- **Keep `<lab>/NOTES.md` up to date as you go:** what is done, what was found with its number, what comes next. If your connection drops, another agent takes
  over from your folder. Save data files whole (write to a temporary name, then rename).
- Search before you build: `PYTHONPATH=src .venv/bin/python -m lemma recall "words"`, and the ledgers in `vault/30-Research/`.
- Free public data only: no accounts, payments, or getting round a block. **Read a site's robots.txt before the first scripted request**; when it closes the
  page to scripts, or the site refuses them, use another source, not a disguise. Name yourself `paper-research-reader` in a User-Agent; no personal
  details, no project name. Keep requests slow.
- **No home-folder path in any file you write** (scripts, notes, JSON, logs): the repo is public and the release check refuses it. Use paths relative to the project, or
  `Path(__file__).resolve().parents[n]`. Scratch files stay in your lab folder.
- Save big files as `.parquet` in `<lab>/data/`. Tool output above about 4 KB is cut: print short summaries.
- Kill weak ideas fast, then spend the time on the two or three best. Do not stop at the first null: change the angle.
- Hand back `<lab>/report.md` (one page: what you built, rolling yearly table, luck checks, sameness, what could break it, tier, and which free live source
  would feed it every day), the daily returns of each survivor as `<lab>/returns_<name>.csv` (`date,ret`, 1x, after costs), and runnable code.
