# Flow Machine: is its tested result inflated by the positioning-file leak? (2026-12-23, finished)

**No.** The leak exists in its data, but the book does not use it. Keep the shown figures.

2022 to November 2026, 1x, after costs, lab's code and yearly choice:

| Version | A year | Sharpe | Worst fall | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---|---|---|---|---|---|---|
| Original, rerun (equal to the lab's file to 1e-9) | 31.8 | 1.87 | 14.7 | 5.2 | 35.0 | 42.6 | 48.1 | 29.8 |
| (a) hidden wherever the leak can act | 32.6 | 1.90 | 14.7 | 5.2 | 35.5 | 45.2 | 50.7 | 28.4 |
| (a2) and in a coin's first month on the list | 32.1 | 1.88 | 14.7 | 5.2 | 35.6 | 42.2 | 51.7 | 27.8 |
| (b) the ten facts removed | 31.9 | 1.88 | 14.7 | 5.2 | 35.0 | 42.9 | 48.3 | 29.7 |

Daily gap to the original: (a) +0.6% a year, t 1.5; (a2) t 0.4; (b) t 0.1. All noise.

The round 19 reviewer's own rebuild with the lab's layer years (the 30.7%, 1.80, 16.4% in the live module): original reproduced exactly,
(a) 30.5, 1.79, 16.4; (a2) 30.2, 1.78, 16.4; (b) 30.9, 1.83, 16.4.

## Where the leak can act (`cover.py`)
- Files: member months of `perp_members_100.json` plus the month before entry. Membership is ranked on the 30 days before the month, so it is
  known when the month starts. Among members 99.9% of coin-days have open interest, so nothing leaks there.
- Non-members inside the daily top 100: 98% have a value if they enter the list next month, 0.0% if they do not. That is the leak: 7.8% of the
  top-100 coin-days with a value, 5.0% without. Version (a) hides every non-member day (12.8%).
- The machine never looks past rank 100, so hiding values there alone changes nothing.

## Why it does not matter (`diag.py`)
- The trade "long non-members with a file, short those without" makes Sharpe 3.75 before costs here, so the test would see the leak.
- A missing fact counts as 0 (neutral), and each of these facts is a rank among coins that have it. The book's net weight on the coins about to
  enter is +0.0003 of the account.
- The ten facts (oi7, oi30, oi_qv, flow_oi7, flow_oi28, ls7, ls_chg, tta7, ttp7, smart7) were kept 0, 0, 1, 3 and 4 times in 2022 to 2026, of
  33, 30, 30, 34 and 37 facts.

## Live module (`live.py`, `live_gap.py`)
- A gap is neutral, and zeros are read as gaps. Blanking one coin's five inputs moves its own weight up in 24 coins and down in 20 (mean +0.0006,
  t 0.6; average weight 0.022). All five gone for every coin: weights still correlate 0.99 (2026 pick) and 0.97 (2027 pick).
- Live caches: no missing value in 14,216 and 6,227 coin-days.
- The saved picks came from past books built on the leaky files. Repaired, 2026 keeps 36 facts instead of 37 (`ls_chg` t -1.9 instead of -2.2).
  For 2027 the same seven of the ten pass at the end of October 2026. The 1 January rerun of `wire_flow_machine.py pick 2027` still reads the old books.

## Files
`run.py` (lab's version; `zoo` rebuilds all 68 past books: gap 0.0), `rev.py` (reviewer's version), `go.sh` (runs one through the queue).
Returns: `data/returns_flow_machine_{base,mask,strict,drop}.csv`, `data/returns_reviewer_*.csv`.

## Not checked
- Complete files for the 12.8% of coin-days without membership: not on disk. Live has them, the test counts them as neutral. (b) says they matter little.
- The 2027 pick itself with repaired books up to 21 December.
- Flow Book v2 and ML Book (round 19 checked them), and gaps in premium and spot facts (round 20's reviewer found they do not flatter).
- Checked after all: the top traders' ratios are missing for 19% of member coin-days, but in the whole market at once (287 days, nearly all in 2022), so that
  gap says nothing about a coin.
