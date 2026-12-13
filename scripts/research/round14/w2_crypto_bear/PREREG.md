# W2 crypto bear-regime book: pre-registration (written 2026-12-11, before any result of this workstream was read)

Owner: Rassam. Writer: W2 of round 14. Folder: `scripts/research/round14/w2_crypto_bear/` (the only place this workstream
writes). Rules above this file: `../BRIEF_COMMON.md` and `../../idx_round13/BRIEF_COMMON.md` (method items 1-8 and 10).

What was read before this file was written (no result of this workstream existed yet): both BRIEF_COMMON files, the
whole Crypto research ledger, the round 10 note section 2 and its stored cell table
(`data/results/research/crypto_round10/limit_plans/a_cells_by_year.md`, the plain and BTC-gate rows), the shape (not
the numbers) of the stored trade lists named below, `config/markets.yaml` (crypto costs) and the engine's fill code.

## Regime label (shared, not redefined)
`../regimes_crypto.csv`: BTCUSDT daily; bull = close > SMA200 and SMA50 > SMA200; bear = both below; mixed = else.
A decision at the close of UTC day t reads the label of day t; a decision inside day t+1 (an intraday plan, an hourly
notice) reads the label of day t (the last closed day). Fill at t+1 or later. No variant label is used.

Split: design = signal before 2022-01-01; validation = signal on or after 2022-01-01. Bear episodes from
`../episodes.csv` plus the brief's live one: design 2018-03-31..2019-04-01, 2019-11-08..2020-01-27, 2021-06-19..2021-08-18;
validation 2022-01-14..2023-01-12, 2024-08-10..2024-10-13, 2025-11-16..2026-08-18, 2026-12-04..2026-12-11. Bear days
outside these episodes (short runs under 40 days) still count as bear days in the cells.
Data end: spot daily and the stored plan walks end 2026-11-27, perp 1h 2026-10-31. The live episode 2026-12-04..12-11
has no bars here: it is scored only through the paper book.

## Task 2: regime table of what exists (descriptive; no version counted)
Sources (as stored; nothing re-tuned):
1. Bot level-limit plans, D-157 plans as re-walked by round 10 (`crypto_round10/limit_plans/walk_{intraday,swing}_{design,holdout}`),
   2020-01 to 2026-11-27, 571 PIT coins (Binance spot candles, real funding where a perp existed). Exits scored: `prot`
   (the bot's guard, D-135) and `hold`; 1x and 2x costs as stored. Cells: kind (intraday, swing) x side x regime x split.
   Per bear episode for the LONG plans: fills, sum R, mean R (what switching longs off would have saved).
2. Listing Decay Short (`crypto_round11/sizing_book/lds_design`, `lds_holdout`, real funding, column `r`, 2x `r_2x`).
3. Delisting Notice Short (`crypto_round11/sizing_book/dns_trades`, 72 h, 2 ATR stop, column `r`, 2x `r_2x`).
4. Daily families from round 2's stored engine runs (spot bars, flat funding 0.01%/8h, PIT top 40 with dead coins,
   trades kept only in a coin's member months): Donchian v1 (`crypto-trend-donchian-34a3eaba8691`), Donchian v3
   (`crypto-trend-donchian-v3-6401bafc2c0f`), Crash Rebound v2 (`crypto-crash-rebound-v2-8905a0d92f57`), Cross-Sectional
   Momentum (`crypto-xs-momentum-4b5749453ac2`), Trend Pullback (`crypto-trend-pullback-f0a9aab606ac`). 1x rows and their
   x2 twins.
5. The paper book (`data/portfolio/paper.json`, read-only), closed crypto trades by setup x side x label at opening.

Per cell: trades, distinct signal days, win %, break-even win %, mean R (1x, 2x), PF, day-clustered bootstrap 90% band.
On/off rule per rule x regime (judged on validation, design beside):
- ON: validation mean R > 0 at 2x, >= 30 trades, day-clustered bootstrap 5th percentile > 0, and design mean > 0 where
  design has >= 30 trades.
- REDUCED: validation mean R > 0 at 1x but one ON item fails.
- OFF: validation mean R <= 0 at 1x (or < 30 validation trades and design mean <= 0).
- N/A: fewer than 10 trades in both splits (the rule does not fire in that regime).
A rule that already failed a held-back look stays out whatever its cell shows; its ON cell reads "does not lose there",
not "re-adopt". Round 10 already split the level-limit plans by a BTC gate (close under its SMA200 and EMA50, a variant
of the shared label): intraday short design -0.17R (33,853 fills), 2024-07 on -0.09R; swing short -0.01R / -0.03R
(protect exit, `a_cells_by_year.md`). So the bear-only short level-limit plan (brief candidate b) is a failed family and
is NOT a new rule here; its shared-label cells are reported in Task 2 only.

## Task 3: new bear rules (32 versions, 5 families; budget 40, 8 left unused)
Common mechanics (own daily simulator, reconciled first against `edgewise.backtest.engine.run` on F1.1 written as a DSL
YAML in this folder, on the same bars and flat funding; the gap is reported):
- Bars: Binance spot daily (`data/cache/binance_vision/spot_1d`, dead pairs included). Universe on day t: the coin is
  in `pit_top100.json` for t's month (rank = list order); from 2020-01-01 its USDT-M perp must also exist by day t (first
  bar of `perp_1h`, or the funding history). Before 2020 no perps existed: those trades are a spot-price proxy (stated).
  A coin needs >= 60 daily bars in its current listing segment (gap > 5 days starts a new segment). A signal day with
  volume 0 or high == low is skipped.
- Signal at the close of day t (data to t only, label of t), fill at the open of t+1 with slippage. One position per coin
  at a time. Stop distance `dist` is fixed at the signal close; stop = fill -/+ dist, target = fill +/- k*dist (engine
  convention). Each later bar: open beyond the stop = stop_gap at the open; else stop touched = stop; else target touched
  = target (stop first when both). Exit rules and time stops are decided on a close and filled at the next open.
- Costs: perp taker 0.05% a side, slippage 2 bps (BTC, ETH) or 10 bps (others) on every fill. Funding: the coin's actual
  USDT-M funding settlements in (entry, exit] (`funding_archive`, then `funding`), a long pays rate x notional, a short
  receives it; where no settlement series covers the hold (before 2020, or missing), 0.01%/8h charged against the
  position. 2x costs = fee, slippage and flat funding doubled; actual funding unchanged.
- R = net return per unit of notional / (dist / fill). Partials: none.

F1 Bear rally-fade short (8). Why: bear rallies into a falling average are where trapped longs sell. Parents: lab
`bear_short` (daily, -0.07R, today's top 40, IS) and `rallyfade` (4h, -0.00R) (A12); round 4 B4 bear rally fade (4h, PIT
with dead coins, actual funding, -0.039R design, -0.235R second half) (A32); round 6 bear-bounce shorts (validation
+0.49 to +0.84R, failed at 70/100-day averages, weak in training) (B15). Failure causes named: squeezes and funding
against shorts, survivorship. New here: the shared trend-state label, the coin's own downtrend, a daily rejection.
Common: label bear; coin close < SMA50 and SMA20 < SMA50; stop dist = max(high over the last 3 days) + 0.5*ATR14 - close.
- F1.1 high >= SMA20 and close < SMA20 and close < open; target 2R; time stop 10 bars; top 100.
- F1.2 as F1.1 with SMA50 in place of SMA20 in the touch (high >= SMA50, close < SMA50).
- F1.3 as F1.1, target 3R, time stop 20.
- F1.4 as F1.1, rank <= 30 only.
- F1.5 as F1.1 plus the coin's 30-day return < BTC's 30-day return.
- F1.6 as F1.1 plus the coin's mean funding over the last 3 days > 0 (longs paying into the rally); no funding = no trade.
- F1.7 bounce fade: close >= 1.15 * the lowest close of the prior 5 days, close < SMA50, close < open; stop dist =
  high + 0.5*ATR14 - close; target 2R; time stop 10.
- F1.8 as F1.7, target 3R, time stop 20.

F2 Bear capitulation-flush long (8). Why: forced selling overshoots and bear-market rallies are sharp. Parents: Crash
Rebound v1/v2 (PIT top 250 holdout +0.293R on a few crash days, F on all perps +0.014R, 2025 +0.02R, 2026 -0.04R)
(A04, A19, A39, B02); Capitulation Confirm (holdout D, +0.089R, -0.282R without best 3) (A36); Market Flush Rebound
(4h, design +0.274R, holdout -0.224R) (A28). Cause named: a few crash days carry the mean. Common: label bear on the
trigger day; long; stop dist = close - (the trigger day's low) + 0.5*ATR14; exit on a close >= SMA10 (next open) or
time stop 7 bars unless stated.
- F2.1 trigger BTC 3-day return <= -10%; buy every coin of rank <= 10.
- F2.2 trigger BTC 3-day return <= -10%; buy coins of rank <= 30 with their own 7-day return <= -20%.
- F2.3 trigger BTC 7-day return <= -15%; rank <= 10.
- F2.4 trigger BTC 7-day return <= -15%; rank <= 30 with own 7-day return <= -20%.
- F2.5 as F2.2 but wait for the coin's first up close (close > prior close) within 3 days after the trigger; signal
  that day; stop from that day's low.
- F2.6 as F2.2 with target 2R and time stop 10 (no SMA10 exit).
- F2.7 as F2.2 on rank <= 100.
- F2.8 as F2.5 on rank <= 10.

F3 Bear negative-funding squeeze long (6). Why: crowded shorts pay longs and get squeezed (the squeezes that wreck
shorts, List F item 11). Parents: round 4 B5 funding extremes (long the lowest funding third while BTC was above its
200-day: -0.001R; short the highest third in bear: -0.035R) (A33); pump round 1 P3 (1h/4h dump rebound after an OI
flush with negative funding, failed training) (A50); funding-extreme shorts (69,120 versions, all failed training)
(A44). New cell: the long side in bear, daily. Common: label bear; f3 = mean of the coin's funding settlements over the
3 days to the close of t; stop dist = close - lowest low of 5 days + 0.5*ATR14; target 2R; time stop 10. Funding
starts 2020-01, so design = 2020-01-01..01-27 and 2021-06-19..08-18 bear days only.
- F3.1 f3 < -0.03% per 8h and close > prior close.
- F3.2 f3 < -0.05% per 8h and close > prior close.
- F3.3 f3 in the lowest 10% of that day's universe (>= 20 coins with funding) and close > prior close.
- F3.4 f3 < -0.03% and close > prior high.
- F3.5 as F3.1, target 3R, time stop 20.
- F3.6 f3 < -0.03%, no price trigger.

F4 Liquid-coin bear breakdown short (6). Why: trend-followers shorted crypto profitably in 2018 and 2022 on liquid
coins; squeezes hit thin coins. Parents: round 4 B1 bear breakdown (Donchian v1 inverted, PIT with dead coins, actual
funding: -0.154R, second half -0.460R) and B2 (-0.289R) (A30); round 6 short breakdowns (0 of 30 positive in
validation, top 40/100) (A41). New here: liquid coins only and the shared label. Common: label bear; close < lowest low
of the prior 20 days and close < SMA50; stop dist = 3*ATR14; exit on a close above the highest high of the prior 10
days (next open) or time stop 30.
- F4.1 rank <= 10.
- F4.2 rank <= 5.
- F4.3 55-day breakdown in place of 20, rank <= 10.
- F4.4 rank <= 10, stop 1.5*ATR14, target 2R, time stop 10 (no channel exit).
- F4.5 rank <= 10, stop 2*ATR14, target 2R, time stop 10.
- F4.6 as F4.1 plus BTC's own close < its lowest low of the prior 20 days.

F5 Regime-switched book (4). Components chosen on design data only:
L* = the Task 2 daily long (Donchian v1, v3, Crash Rebound v2, XS momentum, Trend Pullback) with the highest design
mean R over bull + mixed signal days; S* = the F1/F4 version with the highest design mean R among those with >= 30
design trades and design mean > 0 (none = no short leg); F2* and F3* likewise from F2 and F3.
- E1 L* on bull + mixed days, S* on bear days.
- E2 L* on bull days only, S* on bear days.
- E3 E1 plus F2* on bear days.
- E4 E1 plus F3* on bear days.
Each book is judged on its trades against L* alone (all regimes) and the bear leg(s) alone.

## Controls (round 13 method item 6)
(a) same coin, random bear days of the same split on which the coin is in the universe, same side, same stop formula
and exits; (b) same signal day, a random other coin in the universe that day, same side, stop formula and exits.
200 draws, one substitute per real trade. Beats = real mean R above the 95th percentile of the 200 draw means.
For F2 (a market-event rule) control (a) draws random bear days (the event is the signal); for F5 controls are not
applied to the book, only to its legs.

## Pass rule (the brief's paper-route rule, made exact; stricter where stated)
Design (signal before 2022-01-01): >= 30 trades or >= 20 distinct signal days; mean R > 0 and day-clustered bootstrap
(2,000 resamples of signal days) 5th percentile > 0; PF >= 1.2; mean R > 0 at 2x costs; beats both controls.
Validation (2022-01-01 on): >= 30 trades or >= 20 signal days; mean R > 0; mean R > 0 at 2x; PF >= 1.1; mean R > 0
after removing the best 3 coins AND the best 10 signal days together (stricter than either alone); beats control (a);
mean R > 0 in at least half of the validation bear episodes it traded in (bull/mixed rules: in at least half of the
calendar years it traded in).
Finalists: at most 3, only among versions passing every design item, ranked by the design bootstrap 5th percentile.
Validation is computed and reported for every version, but only finalists chosen on design alone are judged on it.
Version count (32) is printed beside every finalist. A finalist that passes goes to the paper route (0.25% a trade,
stop at -5R or 30 trades under 0R, promotion at 30+ trades averaging +0.15R). Reported truthfully, never forced: win
rate (with break-even), planned reward:risk, trades a year, demo max drawdown at 1% risk (config/risk.yaml) and at 0.25%.

## Holdout looks
None spent: this round has no historical holdout; validation is the post-2021 history already read by earlier rounds
for other rules (Table C). A pass earns a paper forward test, not a claim of edge.

## Deviations
Logged in `report.md` under "Deviations", with the reason, never made silently.
