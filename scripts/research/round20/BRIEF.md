# Round 20: new data, new uses, new markets (2026-12-23)

Rassam liked round 19: it searched freely and found 27 strategies that survived review. He wants the same again and does not want the
same ideas with other settings. So: go off script. There is no cap on versions or parameters, no pass bar, no banned family and no
"already tested". Odd data, strange ideas, inversions, combinations, leverage, concentration, machine learning and options are all welcome.
Aim for returns that would change his account.

## What is different this time
- 25 round 19 books already trade on paper. A twin of one of them adds nothing: Flow Book v2 and Flow machine turned out to be one bet.
- Each lab starts from data, a market or a use that round 19 did not have.
- What round 19 dropped (162 ideas, with the numbers) is in `vault/30-Research/2026-12-22 Strategies round 19.md`. Retry one only with
  something really new, and say what is new.

## What stays, because a wrong number makes no money
1. A signal uses only what was known at that moment. The fill comes after it, at a price that was really available.
2. Charge real costs: crypto perps 0.05% a side plus slippage (2 bps majors, 10 alts, 100 memecoins) and real funding; spot 0.10%;
   IDX 0.15% buy, 0.25% sell, one tick a side, 100-share lots, limit-lock days cannot fill, no shorting; US ETF and stock 0.05% a side
   (small caps: the measured spread); other stock markets: their real tax, commission and lot size, with the source; leverage pays
   financing, shorts pay borrow. Include dead and delisted names, or say how much leaving them out flatters the result.
3. Count every version you try. Log them in `trials.csv`.
4. Leverage is allowed but is not an edge: show the same rule at 1x beside it, with drawdown and the chance of losing half.
5. Check a new data source by year before you trust it: flat bars, zero prices, jumps, missing names, and when each value was really
   published. Data that is revised later counts from its first publication, not from the date it describes.
6. Losing is a finding. Never dress it up. One true +40% a year is worth more to him than ten false +400%.

## How to judge without a pass bar
- **Rolling proof (main number):** each year, let your procedure choose rule and parameters from earlier years only, trade the next year,
  and chain those years. Everything you claim comes from this chain.
- **Fresh proof where it exists:** a market, venue, data source or date range no earlier round used, and December 2026.
- **Luck check:** random entries of the same exposure, and simple buy and hold at the same volatility. Quiet strategies: Treasury bills.
- Report by calendar year, without the best year, at 2x costs, and with the number of independent days or events.
- **Sameness check:** run `.venv/bin/python scripts/research/round20/same.py <your returns csv>`. It prints the correlation with every
  round 19 book. Above 0.7 it is the same bet: say so, and say what it adds.

## Tiers for the verdict
- **WIN:** rolling proof beats both luck checks and cash, positive at 2x costs, and positive without its best year.
- **MOONSHOT:** large rolling return, but one of those fails or the sample is thin. Worth a small paper account.
- **DEAD:** no.

## Practical
- Project root: `.`. Python: `.venv/bin/python` with `PYTHONPATH=src`. The package is `lemma`
  since today (`import lemma`, `python -m lemma`). Older research code says `edgewise`: that still imports, and gives the same modules.
- Work only in `scripts/research/round20/<lab>/`. Do not edit `src/`, `config/`, `strategies/`, `tests/`, `vault/`, `ui/` or
  `data/portfolio/`; the lead wires winners. Paper ledgers and other rounds' folders are read-only. Never start a bot, `make agent`, or a
  place-order call, never touch port 8000, never commit.
- **8 GB Mac.** From the repo root, run anything heavy in the background as `.venv/bin/python scripts/heavy.py <command>`. Two big jobs run
  at once across all labs, the rest wait. Do not use or copy round 19's own `heavy.py`: its queue does not know about this one. A hook sends
  back a script that skips the queue; run it through the queue instead of looking for a way round.
- Your share of the queue is small, so keep jobs short: try an idea on a small slice first, load only the columns and dates you need, float32,
  one symbol at a time, vectorise, and save intermediate results. Cut a long job into parts that do not depend on each other. Aim for about a
  minute a job; go longer only when the answer needs it. Never shorten a test in a way that makes its result less reliable.
- **The Wi-Fi is weak, and a full connection kills the labs** (it did on 2026-12-23: 12 labs died). Fetch any file over about 3 MB with
  `get(url, path)` from `scripts/research/round20/net.py`: one at a time across all labs, with a speed cap. Small requests: one at a time, no
  thread pools, no parallel downloads. Take only the files, coins and years the test needs, and look for the data on disk first.
- **Keep `<lab>/NOTES.md` up to date as you go:** what is done, what was found with its number, what comes next. If your connection drops, another
  agent takes over from your folder. Save data files whole (write to a temporary name, then rename).
- Look first at what exists: `PYTHONPATH=src .venv/bin/python -m lemma recall "words"`, the ledgers in `vault/30-Research/`, and the loaders,
  simulators and data in `scripts/research/round16` to `round19` and `data/cache/`. Reuse them. A dead idea there is a hint, not a ban.
- Free public data only: no accounts, payments, or getting round a block. A site that refuses scripts gets another source, not a disguise.
  Name yourself `paper-research-reader` in a User-Agent; no personal details, no project name. Keep requests slow.
- Save big files as `.parquet` in `<lab>/data/` (git ignores that type, not a big csv). Tool output above about 4 KB is cut: print short summaries.
- Kill weak ideas fast, then spend the time on the two or three best. Do not stop at the first null: change the angle.
- Hand back `<lab>/report.md` (one page: what you built, rolling yearly table, luck checks, sameness, what could break it, tier, and which free
  live source would feed it every day), the daily returns of each survivor as `<lab>/returns_<name>.csv` (`date,ret`, 1x, after costs), and
  runnable code.

## Third run since 21:02 on 2026-12-23
- The two lanes of the afternoon are over: every open lab and review now belongs to one run. Work on the lab your prompt names.
- Most labs were stopped half way when the plan limit was reached. Nothing failed: the folder and its NOTES.md are the work so far.
- **Portfolio lab:** use only `results/lab_<id>.journal.json` and `results/review_<id>.journal.json` plus the claims in your prompt. Files whose lab name ends in `_2` for
  us_arb, macro_new and wildcard are empty answers from the move between lanes: ignore them.
