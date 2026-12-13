# Round 14.5 B crypto: a faster bear label, the live book by label, gated rules (2026-12-12/13)

Owner: Rassam. Folder: `scripts/research/round14_5/b_crypto/`. Prereg: `PREREG.md` (sha256 in `PREREG.sha256`, written
before any result), deviations in `DEVIATIONS.md`. Changes to wire: `changes.md`. Every table: `out/tables.md` (below).

## Verdict
One measured change for the bot: **no swing limit longs while BTC's 30-day return is below -15%** (label L3, chosen on
2020-21 data by the one pre-registered criterion). On the live crypto book it adds **+4.17 pp in design (2020-21) and
+6.93 pp in validation (2022-2026-12-11) at 1x, +4.26 / +5.84 pp at 2x**, gains in every shared-label state in
validation, and +3.22 pp in the current L3 episode (bear since 2026-11-13, three weeks before the shared label). Cost: the
2x validation drawdown is 0.77 pp deeper (12.12 -> 12.89%), the design drawdown 1.61 pp deeper, and it lost 0.32 pp in
the shared-bear live week (a 17% BTC bounce on 12-09). The swing plans stay about break-even after it (-0.002R a fill):
the gate removes a loser, it does not create an edge.
The faster label fixes the lag W2 found: mean lag at turning points 13 days in design (shared 32) and 25 in validation
(shared 72); in its bear runs BTC rose in 31% (shared 75%).
W2's switch calls, measured on the book: +33.2 pp in validation but they were set on validation, and they cost 24.7 pp in
design (drawdown 6.5 -> 20.2%): not robust, not wired. No new rule passes the paper-route rule (25 versions); the best,
a rally-fade short on L3-bear days (N3), passes design and fails validation only on "positive without its best 3 coins
and 10 days" (-0.107R).

## Data (task 1)
Public Binance REST, no key, fetched 2026-12-12 19:16 UTC (`fetch_ext.py`, extension only in `data/ext/`, shared cache
untouched): spot 1d to 2026-12-11 for 489 live pairs + 49 pairs missing from the cache; spot 1h to 2026-12-12 18:00 for
320 coins (PIT top 250 of Oct-Dec 2026); funding for 297 perps; perp 1h from 2026-10-31 for 301 perps. Sanity
(`out/sanity.json`): every overlap with the cache identical (3,912 daily, 7,680 hourly, 7,224 perp-hourly, 12,756
funding rows; 0 mismatches); no zero opens; spot 1d no flat or zero-volume bars; spot 1h 124 flat / 4 zero-volume of
121,280; perp 1h 9,243 flat zero-volume bars, all from 9 settled perps (STG, MITO, STRAX, VELODROME, RAY, GLMR, EPIC, AI,
RAD; not used by any test); 2 pairs with non-ASCII names not fetched; no refusal payloads.
December PIT lists: `crypto_pit_data.pit_members` unchanged; all 111 earlier months reproduce the shared lists exactly.
Swing limit plans 2026-10-01..2026-12-12 regenerated with D-157's own code path (`plans_ext.py`): 2,555 plans; all 1,882
stored plans whose exit was final before 2026-11-27 reproduce exactly (prices, protect R at 1x and 2x, max diff 0.0).
LDS: no new coin listing gave a signal in the live stretch (MON first spot bar 2026-12-02, age 10 only on 12-12; the
other new pairs are tokenized stocks without a perp; `out/lds_live_check.json`); the paper book also holds no LDS trade.
DNS: one delisting notice after round 10's window, 2026-12-08 03:00 (GLMR, GNS, HEI, MOVR): HEI and MOVR shorted with
round 10's own simulator, both stopped within hours (-1.22R, -1.23R; 2x -1.44R, -1.46R); GLMR perp settling, GNS no perp.

## Method in one paragraph
Book: 100,000 demo, no compounding, P&L on the exit day, no portfolio limits (paper, D-108). Swing limit plans: 3 a
decision day (the bot placed about 40 swing limit orders 2026-12-01..12) at 0.3% (`risk_pct.low`, limit plans always
get it), as the expectation over that day's plan pool (every PIT top-250 coin, both sides, unfilled = 0R; protect exit;
a switched-off side's slots refill from the other side, as `limit_offers` would). LDS 1% (FLAT), DNS 0.25% (RISK_CAP,
delistings only, as the live rule). Labels gate the last closed UTC day. Engine proof: the limit plans are D-157's engine
path reproduced exactly; N3-N8 reuse W2's `sim.py`/`fam.py` unchanged (W2 reconciled F1.1 to the engine: 962/962 days,
mean gap 0.0008R); DNS uses round 10's `short_trade` unchanged.

## Versions (25 of 40)
Labels L1-L8 (8); book policies P1s, P1f, P2s, P2f, P3s, P3f, P4f (7); rules N1-N8 (8); L3 cut -10% and -20% (2).
Finalists: none for the paper route; one bot gate (P1f).

## Could not test
The bot's real picks (agent choice among the 15 best-scored offers; the score is not stored, so the pool mean stands in);
the D-182 stale exit on swing plans (protect exit only, as the brief asked); intraday plans in the live stretch (off for
the bot; stored to 2026-11-27, reference only); plans and trades still open at 2026-12-12 18:00 are marked at the last
close (live week: 24 of 34 long fills and 54 of 94 short fills); 30 stored swing plans from before 2026-10 still open at
2026-11-27 stay marked at that close; DNS has no design data (notices start 2022).

## Faults found
1. The shared `spot_symbols.json` lacks 23 coin pairs (JUPUSDT, WUSDT, GUSDT, TUSDT, ...): absent from every PIT list
   since 2024 in every round. Adding them changes the lists from 2024-03 on.
2. fapi returns flat zero-volume 1h bars for settled perps (9 here): a cache built from it must drop them.
3. The 2026-10-21 PTB/MITO perp delisting notice is inside round 10's window but not in its DNS list (not re-checked).
4. W2's DNS cell (141 trades) mixed tags into "Delisting Notice Short"; the live rule is delistings only (149 + 2 live).
5. Comparing a limit plan with the market entry of its FILLED plans only is biased (-0.55R to -0.60R in every cell): the
   control must use every plan (DEVIATIONS 3).
6. The paper book (read-only): December swing limit trades closed 3 long +0.094R mean, 8 short -0.362R, all opened on
   L3-bear days; too few to judge.

## A. Candidate labels and the choice (design = before 2022)

| label | rule | design mean lag d | val tops / bottoms lag d | bear days % design / val | BTC 60d before entry, median % | bear runs BTC rose % | P1 design delta 1x / 2x (pp) | eligible | now bear since |
|---|---|---|---|---|---|---|---|---|---|
| S | shared (SMA50/200) | 31.8 | [0, 41, 74] / [66, 53, 195] | 33.8 / 41.7 | -18.6 | 75.0 | -28.05 / -27.83 | no | 2026-12-04 |
| L1 | sma50x | 17.1 | [24, 17, 37] / [16, 34, 38] | 35.9 / 39.5 | 0.3 | 59.5 | +0.94 / +1.46 | yes | 2026-10-28 |
| L2 | dd90 | 13.7 | [32, 38, 53] / [16, 44, 38] | 42.9 / 33.3 | -10.9 | 61.5 | -5.65 / -5.16 | yes | 2026-11-13 |
| L3 | ret30 | 13.1 | [28, 29, 53] / [13, 2, 25] | 17.6 / 13.1 | -12.4 | 30.8 | +4.17 / +4.26 | yes | 2026-11-13 |
| L4 | don55 | 32.0 | [32, 10, 48] / [64, 51, 70] | 31.9 / 52.2 | -4.4 | 47.4 | -9.80 / -9.66 | no | 2026-11-08 |
| L5 | volbear | 20.7 | [41, 4, 45] / [0, 8, 38] | 16.1 / 24.7 | -7.0 | 54.5 | +1.36 / +1.68 | yes | 2026-11-12 |
| L6 | c200 | 27.0 | [0, 11, 52] / [66, 53, 195] | 41.2 / 48.0 | -10.8 | 75.0 | -23.58 / -23.21 | yes | 2026-11-12 |
| L7 | slope50 | 19.3 | [25, 12, 48] / [16, 44, 38] | 31.5 / 38.3 | -3.3 | 46.3 | -3.54 / -3.34 | yes | 2026-11-08 |
| L8 | breadth | 21.9 | [13, 4, 31] / [16, 10, 35] | 22.7 / 49.5 | 0.7 | 52.3 | -5.69 / -5.47 | yes | 2026-10-22 |

Chosen: **L3**.

## B. The live book by policy (100,000 demo; % of the demo; DD = max drawdown)

| policy | window | total 1x | total 2x | vs P0 1x / 2x | DD 1x / 2x | swing % (fills, mean R) | LDS % (n, R) | DNS % (n, R) |
|---|---|---|---|---|---|---|---|---|
| P0 | design | +34.59 | +23.93 | +0.00 / +0.00 | 6.51 / 8.26 | +21.97 (981.2, 0.075) | +12.62 (62, 0.204) | +0.00 (0, None) |
| P0 | validation | +107.18 | +57.47 | +0.00 / +0.00 | 9.14 / 12.12 | -8.35 (2624.7, -0.011) | +79.54 (371, 0.214) | +35.99 (151, 0.953) |
| P1s | design | +6.54 | -3.90 | -28.05 / -27.83 | 20.76 / 22.31 | -6.08 (1003.6, -0.02) | +12.62 (62, 0.204) | +0.00 (0, None) |
| P1s | validation | +97.51 | +46.24 | -9.67 / -11.23 | 14.66 / 17.14 | -18.01 (2558.5, -0.023) | +79.54 (371, 0.214) | +35.99 (151, 0.953) |
| P1f | design | +38.76 | +28.19 | +4.17 / +4.26 | 8.12 / 9.02 | +26.14 (975.1, 0.089) | +12.62 (62, 0.204) | +0.00 (0, None) |
| P1f | validation | +114.11 | +63.31 | +6.93 / +5.84 | 9.14 / 12.89 | -1.41 (2602.6, -0.002) | +79.54 (371, 0.214) | +35.99 (151, 0.953) |
| P2s | design | +9.90 | +5.71 | -24.69 / -18.22 | 20.2 / 20.41 | -2.20 (880.5, -0.014) | +12.10 (62, 0.214) | +0.00 (0, None) |
| P2s | validation | +140.37 | +112.65 | +33.19 / +55.18 | 12.94 / 13.8 | +30.73 (1477.4, 0.114) | +72.48 (371, 0.244) | +37.16 (140, 1.062) |
| P2f | design | +9.39 | +5.42 | -25.20 / -18.51 | 20.2 / 20.41 | -2.15 (787.5, -0.016) | +11.55 (62, 0.206) | +0.00 (0, None) |
| P2f | validation | +146.00 | +118.11 | +38.82 / +60.64 | 12.94 / 13.8 | +35.89 (1402.4, 0.144) | +72.76 (371, 0.246) | +37.35 (141, 1.06) |
| P3s | design | +19.22 | +7.90 | -15.37 / -16.03 | 23.0 / 26.31 | +6.60 (915.0, 0.024) | +12.62 (62, 0.204) | +0.00 (0, None) |
| P3s | validation | +34.13 | -16.20 | -73.05 / -73.67 | 31.97 / 39.06 | -81.39 (2579.1, -0.105) | +79.54 (371, 0.214) | +35.99 (151, 0.953) |
| P3f | design | +72.74 | +61.24 | +38.15 / +37.31 | 9.81 / 10.2 | +60.12 (869.1, 0.231) | +12.62 (62, 0.204) | +0.00 (0, None) |
| P3f | validation | +81.15 | +32.17 | -26.03 / -25.30 | 18.14 / 22.75 | -34.37 (2649.4, -0.043) | +79.54 (371, 0.214) | +35.99 (151, 0.953) |
| P4f | design | +67.26 | +57.59 | +32.67 / +33.66 | 9.81 / 10.2 | +60.12 (869.1, 0.231) | +7.14 (62, 0.213) | +0.00 (0, None) |
| P4f | validation | +40.47 | +1.35 | -66.71 / -56.12 | 20.14 / 25.85 | -34.37 (2649.4, -0.043) | +38.85 (371, 0.196) | +35.99 (151, 0.953) |

## C. Per validation episode, % of the demo 1x / 2x (signal days in the episode)

| episode | P0 | P1s | P1f | P2s | P2f | P3s | P3f | P4f |
|---|---|---|---|---|---|---|---|---|
| 2022-01..2023-01 | -2.91 / -7.75 | +2.36 / -2.70 | -3.75 / -8.87 | +7.86 / +6.70 | +7.86 / +6.70 | +2.36 / -2.70 | -6.72 / -11.80 | -8.10 / -12.85 |
| 2024-08..2024-10 | +2.91 / +1.88 | -5.69 / -6.59 | +2.91 / +1.88 | -2.68 / -3.07 | -2.68 / -3.07 | -7.35 / -8.27 | +10.29 / +9.19 | +8.82 / +7.84 |
| 2025-11..2026-08 | +16.93 / +4.55 | +17.18 / +3.45 | +20.34 / +7.35 | +20.08 / +13.39 | +20.08 / +13.39 | +17.18 / +3.45 | +24.15 / +12.18 | +19.77 / +10.30 |
| 2026-12 live | -1.03 / -1.18 | -1.35 / -1.52 | -1.35 / -1.52 | -0.61 / -0.73 | -0.61 / -0.73 | -1.35 / -1.52 | -1.35 / -1.52 | -1.35 / -1.52 |
| fast 2022-01-01..2022-02-03 | -1.29 / -1.55 | -0.78 / -1.04 | -2.17 / -2.47 | -2.42 / -2.52 | -1.51 / -1.59 | -3.92 / -4.18 | -6.60 / -6.96 | -6.84 / -7.18 |
| fast 2022-04-26..2022-07-12 | +3.60 / +2.76 | +4.31 / +3.35 | +3.29 / +2.31 | +3.23 / +2.97 | +3.23 / +2.97 | +4.31 / +3.35 | +2.14 / +1.15 | +2.48 / +1.49 |
| fast 2022-08-27..2022-09-16 | -0.58 / -0.82 | +3.37 / +3.11 | -0.15 / -0.43 | +0.19 / +0.17 | +0.19 / +0.17 | +3.37 / +3.11 | -1.67 / -1.96 | -1.87 / -2.13 |
| fast 2022-11-09..2022-12-07 | -1.01 / -1.53 | -1.01 / -1.58 | -0.49 / -1.09 | -0.87 / -1.13 | -0.87 / -1.13 | -1.01 / -1.58 | +0.16 / -0.44 | +0.16 / -0.44 |
| fast 2025-11-04..2025-12-02 | +6.25 / +4.46 | +8.32 / +6.36 | +8.44 / +6.47 | +2.48 / +1.47 | +3.14 / +2.13 | +5.79 / +3.89 | +5.40 / +3.48 | +4.91 / +3.35 |
| fast 2026-02-03..2026-03-01 | +0.30 / -0.40 | +1.04 / +0.02 | +1.04 / +0.02 | +0.61 / +0.41 | +0.61 / +0.41 | +1.04 / +0.02 | +1.04 / +0.02 | +1.04 / +0.02 |
| fast 2026-06-02..2026-07-01 | -0.81 / -1.63 | +0.59 / -0.36 | +0.59 / -0.36 | -1.15 / -1.66 | -1.15 / -1.66 | +0.59 / -0.36 | +0.59 / -0.36 | +0.59 / -0.36 |
| fast 2026-11-13..2026-12-11 | +0.36 / +0.04 | +0.03 / -0.31 | +3.58 / +3.22 | -7.19 / -7.35 | -0.61 / -0.73 | -7.93 / -8.14 | +3.58 / +3.22 | +3.58 / +3.22 |

## D. Where each switch saves or costs: policy minus P0, pp 1x / 2x (days in state)

| policy | window | shared bull | shared mixed | shared bear | L3 bear | L3 not |
|---|---|---|---|---|---|---|
| P1s | validation | +0.00 / +0.00 (828) | +0.00 / +0.00 (224) | -9.67 / -11.22 (754) | +2.24 / +1.33 (237) | -11.91 / -12.55 (1569) |
| P1s | design | +0.00 / +0.00 (468) | +0.00 / +0.00 (144) | -28.05 / -27.83 (119) | -5.08 / -5.02 (96) | -22.97 / -22.81 (635) |
| P1f | validation | +1.13 / +1.13 (828) | +3.57 / +3.39 (224) | +2.24 / +1.33 (754) | +6.93 / +5.84 (237) | +0.00 / +0.00 (1569) |
| P1f | design | +5.00 / +5.02 (468) | +4.26 / +4.27 (144) | -5.08 / -5.02 (119) | +4.17 / +4.26 (96) | +0.00 / +0.00 (635) |
| P2s | validation | +30.61 / +36.36 (828) | -9.99 / -4.77 (224) | +12.57 / +23.59 (754) | -8.23 / -5.52 (237) | +41.43 / +60.71 (1569) |
| P2s | design | -27.67 / -23.07 (468) | +4.54 / +4.48 (144) | -1.56 / +0.38 (119) | +0.68 / +0.94 (96) | -25.37 / -19.16 (635) |
| P2f | validation | +29.93 / +35.73 (828) | -3.68 / +1.32 (224) | +12.57 / +23.59 (754) | -2.61 / -0.06 (237) | +41.43 / +60.71 (1569) |
| P2f | design | -31.44 / -26.83 (468) | +7.82 / +7.94 (144) | -1.56 / +0.38 (119) | +0.18 / +0.64 (96) | -25.37 / -19.16 (635) |
| P3s | validation | -55.01 / -55.76 (828) | -8.37 / -6.68 (224) | -9.67 / -11.22 (754) | -7.25 / -7.87 (237) | -65.79 / -65.80 (1569) |
| P3s | design | +8.00 / +7.28 (468) | +4.68 / +4.52 (144) | -28.05 / -27.83 (119) | -7.25 / -7.18 (96) | -8.12 / -8.84 (635) |
| P3f | validation | -52.40 / -53.17 (828) | +3.20 / +4.43 (224) | +23.17 / +23.44 (754) | +6.93 / +5.84 (237) | -32.96 / -31.14 (1569) |
| P3f | design | +14.85 / +14.17 (468) | +9.25 / +9.09 (144) | +14.06 / +14.06 (119) | +4.17 / +4.26 (96) | +33.98 / +33.05 (635) |
| P4f | validation | -85.38 / -81.76 (828) | +0.49 / +4.17 (224) | +18.18 / +21.48 (754) | +6.93 / +5.84 (237) | -73.64 / -61.96 (1569) |
| P4f | design | +9.62 / +9.88 (468) | +9.38 / +9.27 (144) | +13.68 / +14.51 (119) | +4.17 / +4.26 (96) | +28.50 / +29.39 (635) |

No-refill sensitivity (switched-off slots not traded): P1f: design +34.56, validation +109.79 / +60.15; P3f: design +51.61, validation +97.01 / +55.17 (P0: +34.59, +107.18 / +57.47).

Deviation 1, L3 cut sensitivity under P1 (pp vs P0, 1x / 2x; DD 1x / 2x): cut -0.1: design +2.79 / +3.01, validation +15.94 / +14.57 (DD 9.14 / 12.21); cut -0.15: design +4.17 / +4.26, validation +6.93 / +5.84 (DD 9.14 / 12.89); cut -0.2: design +4.27 / +4.29, validation +1.07 / +0.30 (DD 10.36 / 16.76).

## E. Every label under P1 and P3 (descriptive; only the chosen label is a choice)

| policy label | design delta 1x | validation delta 1x | validation delta 2x | validation DD 1x |
|---|---|---|---|---|
| P1 S | -28.05 | -9.67 | -11.23 | 14.66 |
| P3 S | -15.37 | -73.05 | -73.67 | 31.97 |
| P1 L1 | +0.94 | +26.81 | +25.56 | 10.44 |
| P3 L1 | +30.43 | +13.70 | +13.18 | 14.46 |
| P1 L2 | -5.65 | +5.16 | +3.40 | 10.37 |
| P3 L2 | +20.46 | -41.26 | -42.78 | 22.39 |
| P1 L3 | +4.17 | +6.93 | +5.84 | 9.14 |
| P3 L3 | +38.15 | -26.03 | -25.30 | 18.14 |
| P1 L4 | -9.80 | +19.35 | +17.68 | 14.92 |
| P3 L4 | +12.49 | -11.34 | -13.33 | 27.05 |
| P1 L5 | +1.36 | +3.26 | +1.78 | 10.27 |
| P3 L5 | +32.02 | -35.42 | -36.98 | 27.97 |
| P1 L6 | -23.58 | -0.77 | -2.60 | 14.66 |
| P3 L6 | -9.90 | -49.67 | -51.76 | 31.28 |
| P1 L7 | -3.54 | +13.87 | +11.99 | 10.65 |
| P3 L7 | +23.00 | -17.45 | -19.77 | 20.52 |
| P1 L8 | -5.69 | +18.33 | +16.32 | 13.37 |
| P3 L8 | +17.95 | +0.44 | -2.30 | 20.35 |

## F. New rules gated by the chosen label (paper-route pass rule)

| version | rule (parent) | design n (days) mean [2x] PF b5 | design pass | validation n (days) mean [2x] PF, ex best 3 coins+10 days | failed validation items | live fast episode |
|---|---|---|---|---|---|---|
| N1 | swing limit shorts, fast-bear (bear-only short limit plans) | 490 (81) +0.158 [+0.145] 1.38 b5 -0.010 | False | 2116 (231) +0.113 [+0.083] 1.25 b5 +0.009, -0.028 | ex3c10d | 264 tr 0.4 |
| N2 | intraday limit shorts, fast-bear (same) | 5032 (96) -0.111 [-0.193] 0.81 b5 -0.184 | False | 17191 (222) -0.135 [-0.247] 0.77 b5 -0.184, -0.177 | mean, x2, pf, ex3c10d, episodes | 1015 tr -0.003 |
| N3 | F1.1 rally-fade short, fast-bear (W2 F1) | 390 (91) +0.167 [+0.142] 1.67 b5 +0.017 | True | 852 (146) +0.113 [+0.093] 1.35 b5 -0.021, -0.107 | ex3c10d | 86 tr 0.855 |
| N4 | F1.7 bounce fade, fast-bear (W2 F1) | 179 (49) -0.193 [-0.213] 0.57 b5 -0.413 | False | 266 (90) -0.012 [-0.030] 0.97 b5 -0.208, -0.308 | mean, x2, pf, ex3c10d, ctrl_a, episodes | 22 tr 0.154 |
| N5 | F4.1 20d breakdown short, fast-bear (W2 F4) | 94 (30) -0.047 [-0.067] 0.84 b5 -0.267 | False | 110 (42) +0.063 [+0.053] 1.2 b5 -0.177, -0.407 | ex3c10d, ctrl_a | 11 tr 1.004 |
| N6 | F4.3 55d breakdown short, fast-bear (W2 F4) | 60 (24) -0.081 [-0.105] 0.76 b5 -0.392 | False | 84 (39) +0.102 [+0.092] 1.33 b5 -0.167, -0.395 | ex3c10d, ctrl_a | 11 tr 0.977 |
| N7 | F4.1, fast-bear and not shared-bear (W2 F4) | 47 (15) -0.160 [-0.173] 0.49 b5 -0.427 | False | 34 (9) +0.131 [+0.120] 1.44 b5 -0.402, None | ex3c10d, ctrl_a | 10 tr 1.108 |
| N8 | F1.1, fast-bear and not shared-bear (W2 F1) | 248 (54) +0.195 [+0.176] 1.91 b5 +0.048 | True | 135 (27) +0.556 [+0.540] 3.11 b5 +0.234, -0.282 | ex3c10d | 66 tr 1.116 |

## G. Descriptive: LDS and DNS by the chosen label (trades, mean R 1x, 2x)

LDS {'design bear': [5, 0.332, 0.312], 'design not': [57, 0.192, 0.128], 'validation bear': [26, -0.07, -0.109], 'validation not': [345, 0.236, 0.179]}; DNS {'validation bear': [25, 0.084, -0.164], 'validation not': [126, 1.126, 0.862]}.

Live shared-bear week (signals 2026-12-04..11) swing plans: {'long': {'plans': 73, 'fills': 34, 'open_at_end': 24, 'mean_R_fill': 0.173}, 'short': {'plans': 250, 'fills': 94, 'open_at_end': 54, 'mean_R_fill': -0.196}}; whole L3 episode from 2026-11-13: {'long': {'plans': 257, 'fills': 165, 'open_at_end': 33, 'mean_R_fill': -0.411}, 'short': {'plans': 735, 'fills': 264, 'open_at_end': 67, 'mean_R_fill': 0.4}}.

