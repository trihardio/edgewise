# Round 16, W3 (IDX): report

## Verdict
1. **The red forward test is the near-miss route, and history says it always loses.** I replayed the bot's live path
   (D-193) on 2002-2026 daily bars and 2020-23 and 2024-26 hourly bars. A scan row that has not fired is bought at the
   next open, one row a stock. Near-misses lose in every class, regime, liquidity band and window.
   Demo account (Rp 100 m, fired at 1%, near-misses at 0.3%), validation 2018-26 daily, 1x costs: **-75.6% with
   near-misses against +8.3% for fired setups alone**. Hourly 2024-26: -83.9% against -17.5%. In the 2026 bear
   episode the replay gives -0.42R a trade on hourly near-misses (-0.96R at 2x costs). The live paper book shows
   **-0.96R a trade** on its 17 intraday closes. **Rule: `near_miss` off. The bot buys fired setups only. Unfired rows are
   "setting up", never picks. Stocks under Rp 1 bn a day are out of the bot's universe.**
2. **Part B: no faster turn label beats the current one.** Three labels were preregistered: O'Neil follow-through,
   breadth thrust and washout reclaim. On design, each gives a lower return than the G2 bull label and a deeper drawdown,
   so none is adopted. Every label also loses in the live 2026 bear: B1 -0.31R on 225 trades, B2 -0.73R on 35, B3
   -0.15R on 159. Getting back in sooner would have bought this bear.
3. **Part C: no new rule passes.** 23 versions were scored: Kullamagi breakout, Minervini template + VCP, episodic pivot
   and a smooth-trend filter. Two Minervini versions and one filtered version pass design; all three fail validation.
   The closest is **C2-5** (VCP pivot buy stop, trail under SMA50):
   - Validation: 223 trades, +0.447R (+0.101R at 2x), PF 1.59, +0.72R above random.
   - Demo account: +204% / +98% at 1x / 2x, drawdown -14.9%.
   - It fails three checks. Without its best 5% of stocks it makes -0.32R; without its best 10 days, -0.47R. Only 62%
     of validation years are positive (75% needed).
   - Official grade **C**, not B. It is also -0.91R on 12 trades in the 2026 bear.
   A few runners carry it (List F).
4. **Part D: no IDX sub-daily trade has room.** The round trip is 0.40% in fees plus one tick a side, 1.0-1.9% by tick
   band. That is 1.3-1.6x the median 60-minute bar range and 2.2-3.2x the median 15-minute range of stocks trading
   Rp 5 bn+ a day. No tick band and no liquidity tier gets the round trip under 25% of the 60-minute range. Nothing to
   build on 1-30 minute bars.

So the change this round is defensive: stop the bleed (Part A). No new strategy goes to paper. Prereg:
`PREREG.md` and `PREREG_C.md`, with sha256 in `PREREG.sha256`, both hashed before any result. Deviations are in
`DEVIATIONS.md` (6 items). Versions: Part B 3 and Part C 23, so 26 of 40. Part A is a measurement, nothing tuned.

## Part A: the near-miss bleed (`a_daily.py`, `a_hourly.py`, `a_analyze.py`, `a_book.py`; tables in `out/a_tables.md`)
**Method.**
- Every strategy the IDX scan runs: 8 daily and 8 hourly. `share`, `fired` and the plan are computed exactly as
  `scan.evaluate` does it.
- A near-miss (NM) is a bar with share >= 0.7, not fired, with a valid plan, in a stock that traded in the last 20
  sessions. It is bought at the next open with the rule's own stop, exits and time stops, through the official engine.
- The forced-signal patch reconciles with the plain engine on BBRI x 3 rules: `|dR| = 0`.
- Live-path selection: fired rows first; else each stock's first row by strategy grade, then share; one position a
  stock across all trades.
- Classes: F fired; NC missing only confluences; NG missing a gate (regime, breadth or the Rp 12 bn floor); NT
  missing the trigger; NGT missing both.
- Random control: same rule, same stock universe, same session.
- Rows with a stop under 1% of the price are dropped (deviation 4). They come from ATR collapsing on flat, untraded
  Yahoo bars: 3.7% of rows, 0.4% of fired rows.

**Paper ledger check (read-only).** Of the 22 closed IDX trades, 21 are near-misses: 1 win, -18.33R. The 17 intraday
closes made -16.3R and the 5 swing closes -2.04R. All 23 open trades are near-misses. The missing conditions were
regime 21, breadth 21, the Rp 12 bn floor 18, `close > year_high` 17 and clean trend 10. Some near-misses were bought
at the wrong hour (`hour >= 10` missing on 5).

**Live path, daily (mean R at 1x [2x]; win rate (break-even win rate)).**

| window | class | n | win (BE) | mean R | vs same-session random |
|---|---|---|---|---|---|
| design 2002-17 | F | 619 | 27% (18%) | +0.598 [-0.407] | +0.735 |
| design | NC | 1,359 | 26% (20%) | +0.276 [-0.297] | +0.338 |
| design | NG | 576 | 24% (25%) | -0.092 [-0.768] | -0.010 |
| design | NT | 45,908 | 18% (37%) | -0.410 [-1.067] | -0.235 |
| design | NGT | 1,803 | 17% (39%) | -0.493 [-1.040] | -0.266 |
| validation 2018-26 | F | 862 | 20% (18%) | +0.097 [-0.167] | +0.062 |
| validation | NC | 1,048 | 23% (22%) | +0.016 [-0.187] | +0.078 |
| validation | NG | 2,164 | 21% (18%) | +0.098 [-0.103] | +0.212 |
| validation | NT | 47,455 | 18% (24%) | -0.088 [-0.327] | -0.048 |
| validation | NGT | 7,494 | 19% (23%) | -0.079 [-0.330] | +0.037 |

- By regime (all near-misses): design bull -0.400R, mixed -0.256R, bear -0.420R. Validation bull -0.099R, mixed
  +0.088R, bear -0.100R. At 2x every cell is -0.31R to -1.19R.
- NG in bear: design -0.182R [-0.673R], validation +0.006R [-0.166R].
- 2026 bear episode: near-misses -0.229R (2,203 trades, 18% win against a 36% break-even); 0 fired.
- **NT, a row missing its trigger, is 90%+ of what the route buys.** Round 15's one-clause fix (skip rows missing
  `regime(`) would leave all of it.

**Live path, hourly.**
- All near-misses: Kaggle 2020-23 -0.134R [-0.385R] on 15,023 trades; app 2024-26 -0.494R [-1.671R] on 16,496 trades.
  The 2024-26 bear cells are NG -0.387R and NGT -0.617R.
- Fired hourly entries also lose: -0.192R and -0.160R. D-187 keeps the 8 hourly rules scanning; this is their third
  failed read.

**Liquidity bands (live path, validation, 1x [2x]).**

| band | daily F | daily NM | hourly F | hourly NM |
|---|---|---|---|---|
| < Rp 1 bn | +0.014 [-0.331] | -0.066 [-0.364] | -0.280 [-1.701] | -0.753 [-2.275] |
| Rp 5-12 bn | +1.136 [+0.904] | -0.077 [-0.211] | +0.080 [-0.294] | -0.007 [-0.311] |

Under Rp 1 bn, F and NM are both negative at 2x in both windows, so these stocks leave the bot's universe under the
prereg rule.

**Prereg rule outcome.** No NM class passes design: each needs >= 100 trades, > 0R at 2x, PF >= 1.1 and >= +0.05R
over random. So near-misses may be neither bought nor listed as picks.

**Demo accounts (`out/a_book.json`, median of 20 same-day orders, no lot rounding).**

| | daily design 1x / 2x | daily validation 1x / 2x | hourly 2020-23 1x / 2x | hourly 2024-26 1x / 2x |
|---|---|---|---|---|
| fired + NM (today's bot) | -99.9 / -100 | -75.6 / -97.8 | -58.1 / -90.8 | -83.9 / -99.5 |
| fired only | +365.3 / -77.4 | +8.3 / -39.1 | -44.5 / -73.3 | -17.5 / -81.1 |
| fired, Rp 5 bn+ | +11.4 / -8.2 | +50.3 / +13.2 | -45.9 / -66.0 | +14.9 / -30.0 |

The "fired only" rows are fired trades that the live path's near-misses did not block, so they understate fired-only.
The every-stock universe is what turns fired daily trades negative at 2x: ticks are 1-2% of price under Rp 200.

## Part B: faster turn labels (`b_run.py`, `b_book.py`, `out/b_book.md`)
Setup: the 7 daily rules through W1's `run_stock` (Rp 5 bn floor), `regime("idx")` pinned to the bull label or the
turn state. Demo Rp 100 m, 1% risk, lots, median of 200 same-day orders.

| version | design 1x / 2x (DD 1x) | extra non-bull trades, design R 1x [2x] | validation 1x / 2x (DD 1x) | extra trades, validation R |
|---|---|---|---|---|
| G2 (live) | +271.2 / +126.4 (-11.7) | - | +199.1 / +127.5 (-21.0) | - |
| B1 follow-through | +235.6 / +92.7 (-20.1) | 98, +0.280 [+0.083] | +187.8 / +115.6 (-20.1) | 644, +0.252 |
| B2 breadth thrust (2008-17) | +72.7 / +24.3 vs G2 +92.7 / +40.8 | 39, +0.126 [-0.009] | +193.9 / +134.0 (-20.2) | 247, +0.790 |
| B3 washout reclaim | +217.2 / +85.3 (-19.8) | 90, +0.092 [-0.110] | +146.7 / +99.3 (-20.7) | 367, +0.435 |

- None is adopted: each is lower on design at 1x and 2x, with a deeper drawdown.
- B2's validation extra trades look good (+0.79R). But they come after a design rejection, and the 2026 bear gives
  -0.73R on 35 trades with 0 wins. Not wired.
- B1 is on right now (December 2026), so the label would be buying today; it lost -0.31R a trade in the 2026 episode.
- Ledger check: G3-FAST (14.5) and THR (round 14 bear book) were the parents. Both tested different uses and failed.

## Part C: new swing rules (`c_run.py`, `c_analyze.py`, `c_grade.py`, `out/c_design.md`, `out/c_final.json`)
**Every version on design (signals before 2018).** p5 = day-clustered bootstrap 5th percentile.

| version | n | /yr | win (BE) | mean R 1x [2x] | p5 | vs random | vs shifted | pass |
|---|---|---|---|---|---|---|---|---|
| C1-1 KQ stop Xa | 1374 | 82.8 | 11% (28%) | -0.886 [-1.530] | -0.983 | -0.055 | -0.177 | no |
| C1-2 KQ stop Xb | 1333 | 80.3 | 9% (20%) | -0.832 [-1.500] | -0.966 | -0.051 | -0.187 | no |
| C1-3 KQ stop Xc | 1399 | 84.3 | 14% (40%) | -0.943 [-1.560] | -1.017 | -0.078 | -0.178 | no |
| C1-4 KQ mkt Xa | 757 | 45.6 | 14% (22%) | -0.528 [-1.330] | -0.731 | +0.296 | +0.090 | no |
| C1-5 KQ mkt Xb | 745 | 44.9 | 13% (18%) | -0.479 [-1.243] | -0.699 | +0.182 | +0.084 | no |
| C1-6 KQ mkt Xc | 764 | 46.0 | 21% (36%) | -0.618 [-1.372] | -0.766 | +0.145 | +0.053 | no |
| C1-7 KQ stop, SMA200 label | 1637 | 100.1 | 11% (28%) | -0.910 [-1.551] | -0.996 | -0.072 | -0.124 | no |
| C1-8 KQ mkt, SMA200 label | 853 | 52.2 | 15% (22%) | -0.456 [-1.266] | -0.660 | +0.369 | +0.127 | no |
| C2-1 VCP mkt +20% | 103 | 7.4 | 42% (32%) | +0.336 [+0.086] | +0.010 | +0.486 | +0.090 | PASS |
| C2-2 VCP mkt SMA50 | 105 | 7.6 | 34% (30%) | +0.149 [-0.086] | -0.160 | +0.244 | -0.516 | no |
| C2-3 VCP mkt partial | 105 | 7.6 | 40% (36%) | +0.123 [-0.099] | -0.137 | +0.317 | +0.023 | no |
| C2-4 VCP stop +20% | 301 | 19.5 | 32% (28%) | +0.159 [-0.212] | -0.060 | +0.379 | +0.195 | no |
| C2-5 VCP stop SMA50 | 299 | 19.4 | 29% (20%) | +0.532 [+0.118] | +0.114 | +0.646 | +0.421 | PASS |
| C2-6 VCP stop partial | 302 | 19.6 | 34% (33%) | +0.042 [-0.380] | -0.142 | +0.171 | +0.144 | no |
| C2-7 VCP mkt + 10/20 | 68 | 4.9 | 37% (32%) | +0.150 [-0.119] | -0.208 | +0.221 | -0.724 | no |
| C2-8 VCP mkt + SMA200 | 101 | 7.3 | 34% (30%) | +0.125 [-0.114] | -0.176 | +0.169 | -0.440 | no |
| C3-1..5 episodic pivot | 1-10 | <1 | - | - | - | - | - | no (too few: copied opens, deviation 5) |
| C4 C1-5 + R² | 402 | 24.3 | 13% (21%) | -0.615 [-1.419] | -0.851 | +0.136 | +0.070 | no |
| C4 C2-5 + R² | 146 | 10.1 | 28% (16%) | +0.859 [+0.409] | +0.103 | +0.927 | +0.813 | PASS |

**Finalists, validation 2018-26 (one read each).**

| | C2-5 | C2-5 + R² | C2-1 |
|---|---|---|---|
| trades | 223 (25/yr) | 110 | 86 |
| win (BE) | 22.9% (15.7%) | 23.6% (16.9%) | 33.7% (33.2%) |
| mean R 1x [2x] | +0.447 [+0.101] | +0.431 [-0.001] | +0.018 [-0.218] |
| PF | 1.59 | 1.52 | 1.02 |
| mean net % a trade | +3.77 | +3.59 | +0.01 |
| vs random / vs shifted | +0.722 / +0.233 | +0.651 / +0.401 | +0.433 / +0.064 |
| without best 5% stocks / best 10 days | -0.322 / -0.468 | -0.352 / -0.799 | -0.214 / -0.356 |
| years positive (10+ trades) | 62% | 40% | 40% |
| bear label (n, R) | 66, -0.147 | 29, +0.016 | 24, +0.127 |
| 2026 bear episode | 12, -0.912 | 6, -1.216 | 3, -0.441 |
| MC mean R p5/p50/p95 | -0.063 / +0.414 / +1.014 | -0.260 / +0.391 / +1.237 | -0.264 / +0.017 / +0.313 |
| demo 1% 1x / 2x (DD) | +204.4 / +97.8 (-14.9 / -20.5) | +55.6 / +15.9 (-11.1) | +4.1 / -14.5 |
| demo 0.25% 1x / 2x | +25.3 / +3.4 | +11.0 / -1.6 | +0.0 / -4.7 |
| paper-route rule | FAIL (stocks, days, years) | FAIL (2x, stocks, days, years) | FAIL |
| grade-B gates | 6 of 7 (MC dd95 65.8R at 1% fails) | 5 of 7 | 2 of 7 |
| official grade | C (score 68.9, capped: carried by a few stocks) | D | D |

Reference trade lists: `out/ref_trades_C2-5.csv`, `out/ref_trades_C2-5+R2.csv`, `out/ref_trades_C2-1.csv`. The truncation
test (`c_causal.py`) checked 271 signals on 8 stocks: 0 differ.

**Why each family failed, one line each:**
- C1 Kullamagi: the signal-day low as the stop leaves a 2-4% risk against a 0.6-1% round trip. Win rate is 9-21% and
  random entries with the same stop lose -0.8R, so the cost and noise kill it (F4). The 10/20 filter adds nothing over
  SMA200.
- C2 Minervini: positive and beats both controls. But a few stocks and days carry it (F6), and it loses in the 2026
  bear (F1 is not escaped).
- C3 episodic pivot: Yahoo opens are copied from closes in 2006-14, so there are too few readable gaps to design on.
- C4 R² filter: it raises C2's design numbers but halves the sample, and validation fails at 2x.

## Part D: low timeframe arithmetic (`d_arith.py`, `out/d_arith.md`)
Setup: Kaggle 1-minute bars 2021-11..2023-01, 172 stocks at Rp 5 bn+ a day; daily panel 2023-26, 133 stocks. Each cell
is the median over stocks of round trip / median bar range.

| tick band | RT % | 5m | 15m | 30m | 60m | 1d |
|---|---|---|---|---|---|---|
| < 200 (tick 1) | 1.88 | 2.82 | 2.36 | 2.20 | 1.30 | 0.45 |
| 200-500 (tick 2) | 1.84 | 3.55 | 2.74 | 2.45 | 1.47 | 0.42 |
| 500-2k (tick 5) | 1.39 | 3.29 | 2.82 | 2.65 | 1.54 | 0.43 |
| 2k-5k (tick 10) | 1.01 | 3.70 | 3.05 | 2.35 | 1.40 | 0.40 |
| >= 5k (tick 25) | 1.02 | 3.42 | 3.15 | 2.86 | 1.58 | 0.32 |

- The median 1-minute range is 0 (flat bars) for every band but >= 5k.
- Median 60-minute range: Rp 5-12 bn stocks 0.96%, 12-50 bn 0.94%, 50 bn+ 0.76%.
- Even with limit orders (0.40% fees, no tick), the round trip is about 45% of the 60-minute range.
- Stocks with the round trip under 25% of the range: 0 of 172 on 60 minutes, 0 on 15 minutes, 9 of 133 on daily bars.
- **No open idea at 1-30 minutes.** The only place with room is a daily-range event (a gap or limit day). Testing it
  needs the running trade and the order book, which are paid data (ledger List E 9).

## What I could not test
- A survivor-free universe: delisted stocks are missing from the panel.
- The live trade-grade ordering of scan rows: I used strategy grade, then share.
- Intraday fills inside an ARA-locked day.
- Lot rounding in the Part A accounts.
- 200 orders on the Part A books (I used 20).
- C3 on readable opens before 2018.
- Minute data after 2023-01.
- The data after 2026-12-11 (daily) and 2026-11-27 (hourly).

## Faults and bugs found
1. Round 14 W1's `prime_regime` now fails its own probe: `regime.py` keeps closes in `_MEMO`, and the old pin writes
   labels. Anyone reusing W1 or 14.5 code gets wrong labels unless they use round 15 W5's pin, as I did.
2. The near-miss route uses the market price with stops anchored to the buy-stop plan. ATR stops collapse on flat
   untraded bars, giving 0.1% stops (Part A, deviation 4). The live bot would size those to the position cap.
3. Yahoo IDX opens equal closes on 55-98% of liquid bars in 2006-2014. Design-period market entries there fill at the
   next close.
4. Lead's count, confirmed: 21 of 22 closed IDX paper trades and all 23 open are near-misses. INTP is the exception,
   pre-D-193.
