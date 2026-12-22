# Grading audit, round 18 (2026-12-22)

## Verdict
The engine's core is sound: no lookahead, stops, targets, partials, break-even and 2x costs all give the known answer.
**The letters on screen are not sound.** All 26 saved IDX grades were made before slippage became one tick (D-182). Rerun
at today's costs and rules, 17 of the 26 drop a letter or more and none rises.
With the core fixes (`patches.diff`) two strategies pass every gate at B or better besides the retired 52w v8 (B):
**IDX 52w High Hold v10 stays A** and **NASDAQ Oversold Reversal stays B**. Alt v4, on paper now, falls A to C by a hair.
Crypto Listing Decay Short (A) could not be rerun offline. No strategy reaches 1R a trade and passes the gates.

## How it was checked
- Scratch copy of `src/`. The rerun reproduces 9 of 17 saved IDX daily jobs exactly (trades and mean R out of
  sample); 8 differ by at most 11 trades and 0.026R, probably from a refreshed breadth table (cause not traced).
- 15 known-answer cases (`engine_cases.py`): 5 wrong before the patches, 0 after (`cases_before.txt`, `cases_after.txt`).
- Truncation test (`truncate.py`): 14 strategies, 176 cuts, 0 mismatches in signals or closed trades.
- 9 new tests for `patches.diff` and 1 for `drawdown.diff`; all fail on today's code. Backtest, grade, batch, API-route and
  scan tests still pass with both diffs (486 passed). The full suite was not run.

## Findings
Severity = can it move a letter on a real strategy. "Alone" = that change only, at today's costs.

| # | Sev. | Where | Fault and failing case | Effect on real strategies | Fix |
|---|---|---|---|---|---|
| 1 | High, inflates | `grade.py:216` `batch_results` | A saved grade never expires. All 26 IDX jobs lack `slippage_ticks` (10 bps charged, one tick is about 50-60). 7 also gained a `regime()` rule after their test | 17 of 26 letters fall; v8 0.529R to 0.441R; hourly VWAP Reclaim 0.145R to -0.018R | Rerun the jobs (about 20 s each). Patch adds "Out of date" to the reasons and saves a rules hash |
| 2 | High, inflates | `engine.py:349, 369, 300` | IDX limit locks are ignored. A buy fills on a session with one price at the +10% limit; a stop fills on a limit-down session | v10: 7 of 216 entries, +18.7R of its 148R. Mean 0.685R to 0.588R; Alt v4 0.684R to 0.575R | No buy on a limit-up lock; an exit waits for the first session that trades |
| 3 | High, both ways | `metrics.py:80`, `batch.py:257` | Each stock is cut at 70% of its own bars, so 2022 is in-sample for one stock and out-of-sample for another | Alone: Donchian v1 A to D, v3 C to D (1.24R to 0.645R); Elliott v10 F to C | One calendar date for the whole batch |
| 4 | High, both ways | `batch.py:413` `pooled_stats` | The drawdown gate adds up every overlapping trade and books only closed ones. One 60-trade path on 1, 4, 16 stocks reads 8.8%, 30.9%, 77.3% | Sinks: Prior-Day High 69.7% against 13.5% in the account. Flatters: Calm v4 24.2% against 39.9% (SMDM ran 535 to over 2,490, sold at 1,205) | `drawdown.diff`: the paper account, marked daily |
| 5 | Medium, inflates | `grade.py:105` `clustered` | Resamples stocks as if independent; they share months | On saved grades: Donchian v1 A to C, Daily Gap-Down B to C | Resample whole entry months too, same 5% rule |
| 6 | Medium, both ways | `service.py:60`, `batch.py:562` | The 2x-cost gate reads in-sample plus out-of-sample; `risk.yaml` says out of sample | Alone: Calm v3 and v4 C to D. v10 improves: 0.253R to 0.539R | Gate reads trades after the cut |
| 7 | Medium, inflates | `metrics.py:89` `gates` | `monte_carlo_dd95_max_pct: 35` is in `risk.yaml` but no grade reads it | Would fail v8 (35.8%), v9 (50.9%), Alt v3 (38.3%). v10 passes (29.3%) | `mc_gate.diff`, your decision |
| 8 | Low | `metrics.py:39` | 365 bars a year for stocks: a 10% a year account shows 14.3% | Reports only: IDX daily Sharpe about 1.2x too high, hourly about 2.3x. No letter | Count bars from the dates |
| 9 | Low | `batch.py:567` | Gates read rounded figures (0.1496R passes 0.15R); a list with no loser fails profit factor | No current letter | Unrounded, no loser = pass |

Not patched, for you to know:
- **More data can lower a letter:** a rule failing three gates is D with 99 trades and F with 100 (`metrics.verdict`).
- **In-sample near zero:** +0.01R in-sample passes the ratio gate, -0.01R fails it, and +0.70R fails it at the same
  out-of-sample 0.30R. The gate measures decay, not quality.
- **Thin time:** the hourly IDX strategies' out-of-sample trades span 55 to 88 days, one market mood. The
  trade count hides it.
- **Hindsight universe:** "Binance top 40" is today's list. Donchian v1 shows A there, yet its YAML records -0.192R on the
  point-in-time top 40 in 2025-26. I would leave that universe ungraded, as "custom" lists are.
- **IDX delisted stocks** are missing from "All IDX"; size not measured.

Checked and harmless: tick on dividend-adjusted prices (0.001 to 0.005R a trade), slippage charged on target fills (0.002R on
Listing Decay), limit fills on a touch (no strategy file uses `entry.limit`), time zones, pandas 3 units.

## Regrade (`final.csv`)
Saved = on screen. Today = rerun at current costs and rules. Core = `patches.diff`. +DD adds `drawdown.diff`, +MC adds `mc_gate.diff`.

| Strategy | Saved | Today | Core | +DD | +MC | Main reason for the core letter |
|---|---|---|---|---|---|---|
| IDX 52w v10 | A | A | A | A | A | passes; +0.068R without its best 11 stocks |
| NASDAQ Oversold Reversal | B | B | B | B | B | wins average +7.4%, under the 10% swing minimum |
| IDX 52w v8 (retired) | A | B | B | B | C | tick costs |
| IDX 52w Alt v4 | A | A | **C** | C | C | -0.004R without its best 9 stocks: a coin flip on the line |
| IDX 52w v9, Alt v3 (retired) | A | C | C | C | D, C | tick costs |
| IDX Daily Gap-Down (rejected) | B | D | D | C | C | in-sample not positive; months |
| Donchian v1 (retired) | A | A | D | C | D | one date; months |
| Donchian v3 (retired) | C | C | D | C | D | one date |
| Elliott v10 (rejected) | C | F | C | C | C | one date lifts it |
| Near-High Squeeze | C | F | D | C | D | tick costs |
| Foreign Accumulation, Prior-Day High | C | F | F | F | F | loses at 2x costs |
| 9 hourly IDX | 5 C, 4 D | 3 D, 6 F | same | same | same | six are at or below 0R after one tick a side |

Unchanged at C before +MC: Calm v3, v4, v5, Elliott v11, Harmonic v2, Turtle v1 and v2, NASDAQ Gap Drift and Harmonic, Squeeze
Breakout, Crash Rebound v2. +MC takes Calm v3 and v4 to D.

Both paper 52w strategies depend on the year (`years.csv`). v10 (core): 2021 +0.43R, 2022 +0.15R, 2023 -0.51R, 2024 +0.70R, 2025 +1.32R, 2026
-0.74R. Alt v4 has the same shape. These years were also used to tune them, so an A here is not unseen proof.

## The 1R question
Out of sample, core patches, account limits from `risk.yaml` (`final.csv`; every strategy at saved costs is in `one_r.csv`).
"Account" trades are those the account had room for; return is the median of 5 entry orders.

| Strategy | Letter | Mean R | Trades/yr | Total R/yr | Account trades/yr | Account return/yr |
|---|---|---|---|---|---|---|
| NASDAQ Gap Drift | C | 0.91 | 26 | 24 | 26 | 17.0% |
| IDX Calm v5 | C | 0.64 | 58 | 37 | 36 | 25.4% |
| Donchian v3 (today's top 40) | D | 0.65 | 111 | 72 | 39 | 10.3% |
| IDX 52w v10 | A | 0.51 | 73 | 37 | 44 | 19.2% |
| IDX 52w Alt v4 | C | 0.51 | 52 | 26 | 31 | 15.9% |
| IDX 52w v8 | B | 0.37 | 115 | 43 | 61 | 18.4% |
| NASDAQ Oversold Reversal | B | 0.17 | 53 | 9 | 40 | 3.9% |
| IDX Prior-Day High | F | 0.08 | 486 | 39 | 65 | 1.8% |
| Listing Decay Short (saved run) | A | 0.23 | 93 | 22 | 65 | 12.8% |

- The only saved results above 1R (Donchian v3 1.24R, Squeeze Breakout 1.20R) use today's top-40 coins and fall to 0.65R and
  0.62R with one out-of-sample date.
- v8 at 0.37R earned about what v10 did at 0.51R. Mean R ranks account return only partly (rank correlation 0.65).
- A 1R minimum would reject everything here. As a target, read it beside account return and drawdown.

## Not tested
Real funding against the flat 0.01% per 8 hours; Listing Decay under the patches; the ICT, EMA, Donchian v7 and Rebound jobs;
stop-order mode on real data; US and crypto limit rules; Yahoo's wrong IDX opens (known, 21-23% of days).
No strategy versions were run and no sealed file was opened. The drawdown and month rules were written after I had seen their
effect on some strategies; `drawdown.diff` lifts four letters, so judge it on the 1, 4, 16 stock case, not on the letters.

## Suggestion to the lead
Apply `patches.diff`, then rerun the 26 IDX batches before anyone reads another IDX grade. Decide `drawdown.diff` and
`mc_gate.diff` apart: apply in that order; `mc_gate.diff` also needs the gate list in `tests/test_batch.py` updated.
