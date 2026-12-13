# W2 crypto bear-regime book: report (round 14, 2026-12-11)

Saved by the lead from the agent's hand-back (the agent could not write this file); text as handed back, tables in
`out/`.

## Verdict
No new crypto rule passes; nothing goes to paper from W2. 28 new bear versions all fail design; 4 regime-switched
books fail (32 of 40 versions counted). In bear, no long plan earns and the bot's short level-limit plans do not
either; only the two event shorts earn there, and both on few days. Mechanism: the BTC label lags. In the 60 days
before each bear label BTC had already fallen 10-47%, and in 3 of 6 finished bear episodes it rose while labelled bear.

## Pre-registration and deviations
`PREREG.md` written before any result. Clarifications/deviations (none changes a verdict):
1. F2.8 read as F2.5 with rank ≤10 replacing rank ≤30 (keeps its own 7d return ≤ −20%).
2. F4.5 read like F4.4 (target + time stop, no channel exit) with a 2 ATR stop.
3. Demo accounts simplified: each trade risks min(risk, 20% notional cap × stop%) of starting equity, booked at exit;
   no portfolio limit or compounding, so drawdown is overstated for many-position books. Not the app's demo account.
4. Extra reconciliation of F2.7 without its rank filter (long side + an exit rule). Not counted as a version.
5. Live episode (2026-12-04..11) has no bars here (spot daily ends 2026-11-27, perp 1h 2026-10-31); scored only
   through the paper book.
6. Books' L* leg (Donchian v3) had no controls run here; round 6 measured it beats only 63.5% any-day and 81% same-day
   random draws (ledger A41), so every book fails the controls item.

Engine reconciliation (`reconcile.py`, `out/reconcile.md`), same bars, flat funding: F1.1 962 engine trades on 30
alts, 962/962 signal days, exits 100%, mean |gap| 0.0008R (max 0.0057R); F2.7 (no rank filter) 315 trades, 315/315,
exits 100%, mean gap 0.0011R.
Bar sanity (`out/sanity.md`): the 534 pairs ever in the top 100 all have bars; 1 zero-volume bar and 1 flat bar (2018),
no zero opens, 6 gaps of 2-5 days. From 2020 coin-days without a live perp are dropped (20,540 in 2020 to 273 in 2026).

## Task 2: existing rules by regime (`t2_existing.py`, full tables `out/t2_table.md`)
Sources: level-limit plans = D-157 plans as re-walked by round 10 with the bot's protect exit, 362,587 fills (matches
round 10 exactly); Listing Decay and Delisting Notice = round 11 trade lists, real funding; daily families = round 2
engine runs (spot bars, flat funding, point-in-time top 40 with dead coins).

| rule | bear, validation | bear, design | verdict in bear | bull / mixed, validation |
|---|---|---|---|---|
| Intraday limit long | 54,439 fills, −0.103R (2x −0.241), band −0.127..−0.079 | +0.025R | OFF | OFF / OFF |
| Intraday limit short | 57,701 fills, −0.131R (2x −0.272) | −0.189R | OFF | OFF / OFF |
| Swing limit long | 5,080 fills, −0.042R, band −0.096..+0.014 | +0.701R (430) | OFF, weak | OFF −0.056R / ON +0.163R (1,933 fills; design +0.093R) |
| Swing limit short | 5,115 fills, −0.036R | −0.476R | OFF | REDUCED +0.168R (design −0.028R) / OFF |
| Listing Decay Short | 80 trades, +0.107R (2x +0.022); −0.215R without best 3 coins + 10 days | 3 trades | REDUCED | ON +0.292R / REDUCED |
| Delisting Notice Short | 141 trades over 44 days, +0.533R (2x +0.270), band +0.012..+1.121; −0.508R without best | none (notices start 2022) | ON, fragile | ON / OFF |
| Crash Rebound v2 (retired) | 99 trades over 18 days, +0.479R; −1.028R without best | +0.047R | ON, fragile; stays retired | REDUCED / REDUCED |
| Donchian v1 | 167 trades, −0.093R | +1.538R | OFF | OFF / REDUCED |
| Donchian v3, XS Momentum, Pullback | no trades (BTC 200-day filter) | none | N/A | OFF in bull / ON, REDUCED, REDUCED in mixed |

Brief candidate (b), bear-only short level-limit plans, stays out: round 10 already tested it with a BTC gate (a
variant of the shared label): intraday −0.17R design, −0.09R from 2024-07; swing −0.01R and −0.03R. The shared label
confirms it.

Paper intraday limit shorts by label: 67 trades +0.364R opened under "mixed" (27 Nov - 3 Dec), 22 at +0.239R under
"bear": the crash noted in R12-3.

### What switching longs off in bear would have saved
Protect-exit R over the whole plan universe; "saved per 100 trades" positive = switching off helps.

| episode | intraday long: fills, mean R, saved /100 | swing long: fills, mean R, saved /100 |
|---|---|---|
| 2019-11..2020-01 | 667, −0.054, +5.4R | 80, +1.028, −102.8R |
| 2021-06..2021-08 | 3,346, +0.071, −7.1R | 257, +0.591, −59.1R |
| 2022-01..2023-01 | 25,522, −0.088, +8.8R | 2,488, −0.149, +14.9R |
| 2024-08..2024-10 | 4,197, −0.118, +11.8R | 461, +0.400, −40.0R |
| 2025-11..2026-08 | 21,123, −0.132, +13.2R | 1,814, −0.080, +8.0R |
| live, paper only | 10 trades, +0.178 | 2 trades, +0.653 |

Paper book (271 trades: 232 opened under mixed, 39 under bear):

| setup | mixed | bear |
|---|---|---|
| Intraday limit long | 103, −0.097R | 10, +0.178R |
| Intraday limit short | 67, +0.364R | 22, +0.239R |
| Swing limit long | 1, −1.02R | 2, +0.65R |
| Swing limit short | 2, +0.65R | 5, −0.83R |
| ICT Sweep CISD POI (all mixed) | long −0.121R, short −0.476R | none |

## Task 3: new rules (`sim.py`, `fam.py`, `tables.py`; every row in `out/fam_tables.md`)
Universe: spot point-in-time top 100 with dead pairs; from 2020 the coin needs a live perp. Costs: actual funding,
0.05% taker a side, 2 or 10 bps slippage per fill. Controls: 200 draws each. Design = bear days before 2022;
validation = bear days 2022 to 2026-08.

| family (parent: result) | design | validation | verdict |
|---|---|---|---|
| F1 rally-fade short, 8 versions (bear_short −0.07R, rallyfade 0R, B4 −0.039R) | −0.429 to +0.074R | −0.037 to +0.058R; 2024-08..10 episode −0.31 to −0.34R | fails |
| F2 flush long, 8 versions (Crash Rebound v1/v2: few crash days, F on all perps) | −0.217 to −0.526R | −0.145 to −0.413R | fails; other coins same days −0.26 to −0.59R |
| F3 negative-funding long, 6 versions (B5 −0.001R, P3 failed training) | +0.313 to +0.625R | +0.004 to +0.099R | fails same-day random control: other coins +0.20 to +0.63R |
| F4 liquid-coin breakdown short, 6 versions (B1 −0.154R, B2 −0.289R, round 6 0/30) | +0.166 to +0.450R | +0.083 to +0.328R | fails bootstrap (b5 −0.05 to −0.21); −0.16 to −0.40R without best 3 coins + 10 days; 2024 episode negative in all six |
| F5 books, 4 versions (L* Donchian v3, S* F4.3, F3* F3.5; no F2 leg qualified so E3 = E1) | E1 +1.086R, E2 +1.461R, E4 +1.032R | E1 +0.235R vs v3 alone +0.256R; E2 +0.000R; E4 +0.127R | fails: L* failed its controls; books −0.10 to −0.47R without best |

Near-misses: F4.6 validation 82 trades / 24 days +0.328R (+0.317R at 2x), control (a) at the 100th percentile, but
−0.396R without best 3 coins + 10 days, design b5 −0.206. F3.4 validation 438 trades +0.099R, but design beat the
same-day control only at the 31st percentile. No version reached a 60% win rate. Finalists: none. Versions: 32.

## Could not test
The live episode with bars (no cache after 2026-11-27); ICT Sweep CISD POI by label on history (no stored trades);
open-interest extremes (archive starts 2021-12, after every design episode; funding used instead); perp-only and
Bybit-only coins; the 2018-19 design episode is thin (6-21 USDT coins; shorts there are a spot-price proxy).

## Faults found
8 round-10 swing files have no R columns (no fills; skipped with a check); some round-2 trade folders are duplicated;
10 paper trades have no setup name; the live episode is missing from `episodes.csv` (under 40 bars); no cached bars
after 2026-11-27. Not checked: Donchian v3 controls (round 6's figures cited), the bot's own sizing in the savings.
