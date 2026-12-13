# Round 15 W3: minute-level crypto events (saved by the lead from the agent's hand-back, 2026-12-13)

The agent's harness blocked writing `report.md` and `changes.md`; this is its hand-back text, unchanged in substance.
Every number is in `out/tables.md` (built by `make_tables.py` from the JSON files in `out/`).

## Verdict
No new event family passes: no finalist. 30 of 40 versions used (9 Part A cells, 15 round 1, 6 round 2). `PREREG.md`
(+ sha256) written before any return was read; `DEVIATIONS.md` has two items (entries fill on the first 1m bar that
traded; round 2 definitions). The simulator reproduces round 10 on 148 of 149 shared trades (median |dR| 0.000; mean
+1.000R vs +0.996R).

## Part A: Delisting Notice Short entry timing (exits frozen)
Validation 2023-26, 142 trades on 55 days, R at 1x / 2x costs:

| Entry | 1x | 2x |
|---|---|---|
| L1 (one 1m bar after the notice minute) | +1.37 | +1.11 |
| L2 | +1.09 | +0.85 |
| L5 | +0.60 | +0.35 |
| L15 | +0.67 | +0.41 |
| L30 | +0.95 | +0.67 |
| L60 | +0.82 | +0.56 |
| Research entry (next hourly open at least 5 min after the notice) | +0.86 | +0.59 |
| The bot as it runs today (its next check) | +0.50 | +0.22 (2026 at 2x: -0.04) |

- L1 vs the bot: +0.87R a trade, day-clustered bootstrap 5th percentile +0.20 (2x: +0.89R, +0.23).
- The pre-declared rule still FAILS on design: 14 trades on 10 days; L1 trails the bot by -0.52R there, all from one
  event (YFII 2022-04-04).
- The "+3.15R one bar earlier" figure (strategy note; ledger List F item 13) is a lookahead leak: round 10 entered at
  the open of the hour that holds the notice, before the notice was public. It is not a latency result.
- Stop on 1m bars vs 1h bars: no difference (-0.00R).

## Part B: new event families
- F1 perp launch on a coin already on Binance spot (design 98 trades / 95 days): every version <= +0.03R; best V5
  (sell stop under the first hour's low) +0.030 / +0.000. Round 2 best R2-3 (V5 outside bull) +0.098R, bootstrap 5th
  percentile -0.072. V5 vs controls +0.06 to +0.10R but the 5th percentile is negative. Validation window left UNREAD.
- F2-F5 cannot pass (0-14 design events); validation descriptive only: Upbit KRW listing long in the first hour -0.63R
  (133 trades); first Monitoring Tag short at L1 held 24h +0.39 / +0.16 (92 trades, 26 days), beats random in-regime
  shorts (+0.68R, 5th pct +0.25) but -0.60R without its best 10 days.

## Changes for the lead
1. The bot should enter the delisting short at the tested entry (first hourly open >= 5 min after the notice), not at
   its next check, and outside the picker (which can decline it; not modelled). Measured cost of the late entry:
   -0.36R a trade on validation (5th pct -0.87, not significant), -0.07R on design. Not a re-tune of the rule.
2. Option only (failed the pre-declared design check): poll every 30 s and enter at L1.
3. Bug: `binance_notices.coin()` maps both `BOBUSDT` and `1000000BOBUSDT` to "BOB"; the 2026-04 notice named
   `BOBUSDT`, so the live rule would also have shorted `1000000BOBUSDT`. Match the contract a notice names.
4. Correct the "+3.15R" wording in the strategy note and the ledger (List F item 13).

## Data faults
Flat no-trade bars are 24-71% of delisting-coin minutes in 2022-23. Dead perps mapped to later notices (AKRO, ANC,
YFII, LUNA 2.0); the tradable check removed them. Funding cache ends 2026-11-27; 51 symbols filled from public REST.
`data/.gitignore` keeps the 475 MB of downloads out of a commit.

Not checked: Bybit and OKX listings (no design-era history in their APIs), seconds-level fills, notices after
2026-12-08.
