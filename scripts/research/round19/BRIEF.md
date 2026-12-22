# Round 19: moonshots (2026-12-22)

Rassam is tired of rounds that end in "nothing passes". He asked us to dream: improve the good strategies, rescue the bad
ones, invent new ones, and drop the old rules. So the old limits are off: no version cap, no pass bar, no banned families,
no "already tested", no risk-size cap, no market priority, no rule that a strategy must look like a chart setup.
Leverage, concentration, pyramiding, machine learning, options, odd data, inversions and combinations are all welcome.
Aim for returns that would change his account, not +0.1%.

## What stays, because a wrong number makes no money
1. A signal uses only what was known at that moment. The fill comes after it, at a price that was really available.
2. Charge real costs: crypto perps 0.05% a side plus slippage (2 bps majors, 10 alts, 100 memecoins) and real funding; spot
   0.10%; IDX 0.15% buy, 0.25% sell, one tick a side, 100-share lots, limit-lock days cannot fill, no shorting; US ETF and
   stock 0.05% a side; leveraged positions pay financing. Include dead and delisted names, or say how much that flatters.
3. Count every version you try. Log them in `trials.csv`.
4. Leverage is allowed but is not an edge: show the same rule at 1x beside it, with drawdown and the chance of losing half.
5. Losing is a finding. Never dress it up. Rassam would rather have one true +40% a year than ten false +400%.

## How to judge without a pass bar
Most history has been read by earlier rounds, so do not claim a clean "sealed" year. Use this instead:
- **Rolling proof (main number):** each year, let your procedure choose rule and parameters from earlier years only, trade the
  next year, and chain those years. Everything you claim comes from this chain.
- **Fresh proof where it exists:** a market, venue, coin set or date range no earlier round used, and December 2026.
- **Luck check:** compare with random entries of the same exposure and with simple buy and hold at the same volatility.
- Report by calendar year. Say what happens without the best year and at 2x costs.

## Tiers for the verdict
- **WIN:** rolling proof beats both luck checks and cash, positive at 2x costs, and positive without its best year.
- **MOONSHOT:** large rolling return, but one of those fails or the sample is thin. Worth a small paper account.
- **DEAD:** no.

## Practical
- Project root: `.`. Python: `.venv/bin/python` with `PYTHONPATH=src`.
- Work only in `scripts/research/round19/<lab>/`. Do not edit `src/`, `config/`, `strategies/`, `tests/`, `vault/` or `data/portfolio/`;
  the lead wires winners. Paper ledgers and other rounds' folders are read-only. Never start a bot, `make agent`, or a place-order call.
- 8 GB Mac: run anything over about 1 GB or 1 minute through `scripts/research/round19/heavy.py <command>` (two slots for all labs).
  Load only the columns and dates you need, float32, one symbol at a time. Save intermediate results so a restart is cheap.
- Free public data only; no accounts, payments or getting round a block. Big files go in `<lab>/data/` (ignored by git).
- Tool output above about 4 KB is cut: print short summaries.
- Look first at what exists: `PYTHONPATH=src .venv/bin/python -m edgewise recall "words"`, the ledgers in `vault/30-Research/`, and the
  code and data in `scripts/research/round16`, `round17`, `round18`, `data/cache/`. Reuse loaders and simulators. A dead idea there is a
  hint about why it failed, not a ban.
- Kill weak ideas fast, then spend the time on the two or three best. Do not stop at the first null: change the angle.
- Hand back `<lab>/report.md` (one page: what you built, rolling yearly table, luck checks, what could break it, tier),
  the daily return series of each survivor as `<lab>/returns_<name>.csv` (`date,ret`, 1x, after costs), and runnable code.
