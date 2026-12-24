# Round 22: the Nasdaq, better books, better picks (drafted 2026-12-24)

Rassam's words: "Be creative. No restrictions for this one at all whatsoever. Improve and refine, fine-tune, whatever it is. Make all the strategies, make all the stock picks,
crypto coin picks, commodity picks, everything else better. I want you to also focus on NASDAQ as well. I want you to be 99% accurate, or at the very least super duper accurate.
I want you to find an edge for trading, an edge for my portfolio. Green days all day of the week, profits all day of the week."

Same freedom as rounds 19 to 21: no cap on versions or parameters, no pass bar, no banned family.

## His two targets, and how to treat them
- **99% accurate** and **green every day** steer the search. They never bend a number. No honest strategy does either: at a yearly Sharpe of 3 about 57% of days are green.
- Report for every claim the hit rate, the average result, the loss when wrong, and the share of green days, weeks and months. A high hit rate made by a tiny target and
  a far stop, or by not closing losers, is a trap: say so and drop it.
- Accurate also means that our own figures are right. A number that a stranger can rebuild is worth more than a bigger one that nobody can.

## What is different this time
- **The Nasdaq gets six labs.** The app has three rule files for it against 27 for IDX. NQ and ES minute bars from 2017 to 2026 are on disk, and one near miss of round 16 waits there.
- **Books that already trade on paper get repaired and improved**, beginning with paper against backtest and with the IDX table that lacks its dead companies.
- **The picks he sees every day are judged as picks**, not only as strategies.
- Dropped ideas with the number that ended them: `vault/30-Research/2026-12-24 Round 21 dropped ideas.md` (166), `2026-12-24 Round 20 dropped ideas.md` (216) and
  `2026-12-22 Strategies round 19.md` (162). Retry one only with something really new, and say what is new.
- **Do not spend trials on plain direction signals** (D-240): one fact at a time gave no direction edge on any span from a day to three years.

## Known faults, still open when this round began (told by the round 21 tab, 2026-12-24)
- **Corrected by lab idx_dead, 24 December 16:30 (not reviewed yet):** the IDX price table does hold the companies that died from 2020 on. Round 21's check read the close that is carried
  forward, in which no series can end. The real hole is before 2020: 130 of 672 companies have no older price. A stock that stops trading while held is treated differently by each simulator: say which you use.
- Memecoin costs: lab coin_books_2 measured 15 bps a side in the middle memecoin, 28 for nine of ten (5,000 dollar order). Everyone charges 1% a side as the stress figure.
- Binance's all-accounts long/short ratio changed in small coins during 2025: many new short accounts, on Binance alone. The data is right (live equals archive); its meaning moved.
- IDX stopped showing the letter E on 30 November 2026: history has it, live data does not.
- Binance's Telegram channel carries only 195 of 325 notices (D-244). Do not build a delisting rule on it.
- Commit `094ed5f` (24 December, 15:03) changed the app: 58 accounts are on paper, `bot._read` raises when an account file cannot be read, Leveraged Engine A and B were repaired.

## Time (local, what `date` prints on this Mac)
- No deadline from Rassam. The plan: labs hand in by 22:00 on 24 December, reviews by 01:30, the portfolio by 04:00. Nothing is cut short to meet it: an unfinished idea goes under "next"
  with its number so far.
- **LSE Data: 12.5 million rows a day for all labs together, reset at 00:00 UTC (08:00 local).** What is left on 24 December belongs to ndx_stocks_in_play. A 5-minute year of a futures market
  counts as about 345,000 rows, because the plan counts the minutes underneath. Tell the lead before you plan to use more than 500,000.
- The Wi-Fi drops around 06:00 every morning. Start no download between 05:45 and 06:10, and save your work before.
- US markets close early on 24 December and stay closed on the 25th. IDX is closed on the 25th.
- Lab idx_dead saves its repaired table in `scripts/research/round22/idx_dead/data/`. The other IDX labs use it once its NOTES.md says "table ready", and until then the old one.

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

## Traps that broke claims in rounds 20 and 21: check these in your own work before you claim anything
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
- **Sameness check:** `.venv/bin/python scripts/research/round22/same.py <your returns csv>` prints the correlation with every book of rounds 19 to 21. Above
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
- Work only in `scripts/research/round22/<lab>/`. Do not edit `src/`, `config/`, `strategies/`, `tests/`, `vault/`, `ui/` or `data/portfolio/`; the lead wires
  winners. Paper ledgers and other rounds' folders are read-only. Never start a bot, `make agent`, or a place-order call, never touch port 8000, never commit.
- **Keep every job under about 1 GB of memory.** One of 3.7 GB had the whole Mac swapping.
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
- **No home-folder path in any file you write** (scripts, notes, JSON, logs): the repo is public and the release check refuses it. Use paths relative to the project, or
  `Path(__file__).resolve().parents[n]`. Scratch files stay in your lab folder.
- Save big files as `.parquet` in `<lab>/data/`. Tool output above about 4 KB is cut: print short summaries.
- Kill weak ideas fast, then spend the time on the two or three best. Do not stop at the first null: change the angle.
- Hand back `<lab>/report.md` (one page: what you built, rolling yearly table, luck checks, sameness, what could break it, tier, and which free live source
  would feed it every day), the daily returns of each survivor as `<lab>/returns_<name>.csv` (`date,ret`, 1x, after costs), and runnable code.
