# W2 hourly: pre-registration (written 2026-12-11, before any signal or return was computed)

Scope: IDX long-only intraday strategies on hourly bars. (1) at most 6 new families, (2) at most 2 changes to each of
the 8 existing `strategies/idx-intraday-*-v3.yaml`. Only bar sanity (prices, volumes, clock) was read before this file:
`data/results/research/idx_round13/w2_hourly/sanity.json`.

## Windows (fixed)
| Name | Source | Dates | Use |
|---|---|---|---|
| A | app hourly cache, `load_ohlcv(IDX:X, 1h, 2024-12-03, 2026-11-28)`, 838 stocks, 7 bars a day (auction bar 16:00) | 2024-12-03 .. 2026-11-27 | design (spent earlier) |
| B | Kaggle `kaggle_bars.hourly`, 6 bars a day (auction bar 15:00) | 2020-04-16 .. 2021-10-31 | design |
| H | Kaggle, same loader | 2021-11-01 .. 2023-01-06 | holdout, ONE look per finalist |

Signals and order placement must fall inside the window; an open trade may run past the window end (it is closed at
its own exits; the last bar of the data closes anything left). Bars before a window start are used only to warm up
indicators. No statistic of any kind on H signals or returns before the holdout look (price/volume sanity only).

## Session roles (session-relative, same code for both clocks)
first = the day's first bar (09:00); s1end = the day's last bar with hour < 12 (11:00); s2first = the day's first bar
with hour >= 13 (13:00, Friday live 14:00); lastc = the last continuous bar (14:00 Kaggle, 15:00 live); auction = the
closing-auction bar (15:00 Kaggle, 16:00 live). pc = the previous trading day's last close. dATR% = 14-day ATR in % of
close, from daily bars aggregated from the stock's own hourly bars, known at the previous close. M = market proxy =
median over the day's universe stocks of (bar close / pc - 1) at that bar time. A worked-day printout for each family in
both clocks goes to `worked_days.txt`.

## Universe (point-in-time, rebuilt each day from data known at the previous close)
value20 = median of the last 20 sessions' value traded (close x volume) up to the previous session, from the app's
daily cache (2009-01-01..2026-11-28 key); a stock missing there (43 Kaggle codes, delisted later) uses the sum of its
hourly close x volume scaled by the median ratio app/hourly measured on stocks that have both.
- U60 (main): the live intraday scan's rule (`screener/scan.py`): value20 >= Rp 1 bn, the 60 largest by value20.
- U20: the 20 largest (only where a family says so).
- WIDE (robustness row): value20 >= Rp 1 bn and previous close >= Rp 50.
Survivorship: the Kaggle list was scraped around January 2023, so stocks delisted 2020-2022 are missing.
Trades that span a split-like jump (`kaggle_bars.jumps`, same function on live bars) are dropped.

## Fills and costs (one simulator, `sim.py`, reconciled against `engine.run` on one existing strategy first)
- Fees 0.15% buy, 0.25% sell (`config/markets.yaml`). Market and stop fills pay ONE tick of slippage at the fill price's
  band (`idx_tick`). 2x costs: fees x2 and two ticks.
- Next-open market entry: open + 1 tick. Resting buy limit L (rounded down to the tick): fills only when the bar's low
  is at or below L - 1 tick (trades THROUGH by a tick), at min(open, L), no slippage. Unfilled orders count as 0R in
  the per-signal mean; the fill rate is reported.
- Stop (rounded down to the tick): a market sell when touched, at stop - 1 tick; an open at or below the stop fills at
  open - 1 tick. Stop first when a bar touches both. Resting sell target T (rounded up): fills only when the high is at
  or above T + 1 tick, at max(open, T), no slippage. On a limit's fill bar no target can fill (its high may have come
  first); its stop side counts (worst case), as in the engine.
- Time exit at an auction: the auction bar's close - 1 tick.
- Auto-rejection locks by date (dated sources): ARA 35% (<= Rp 200), 25% (<= Rp 5,000), 20% above, all windows. ARB:
  7% from March 2020 to 2023-06-04 (Bisnis 2022-06-17 "ARB asimetris 7 persen selama pandemi"; Bisnis 2023-08-14),
  15% 2023-06-05..09-03, symmetric with ARA 2023-09-04..2025-04-07 (Bareksa 2023-08-31), 15% 2025-04-08..2026-10-18
  (vault `20-Markets/IDX.md`, single source), 7% from 2026-10-19 (Kep-00157/BEI/10-2026). A bar whose high is at or
  below the ARB price (whole bar at the lower limit) cannot fill a sell: the exit waits for the first bar that is not
  locked and fills at its open - 1 tick. A bar whose low is at or above the ARA price cannot fill a buy.
- One open trade or pending order per stock per strategy; a new signal while one is open is ignored. Hard cap 15
  sessions for every trade (exit at the auction of session 15 if nothing else fired).
- Size check: at 1% risk of Rp 100 m (max 20% position) the order value is compared with the signal bar's value traded
  (close x volume; a 09:00 bar with volume 0 uses the median bar value of the previous session). Trades above 5% are
  flagged and counted.

## New families (all long, U60 unless stated; parameters in units of dATR% so one rule reads across price levels)
Each line: who is forced or slow, and why the move can outlive ~1% round trip (0.40% fees + two ticks).
- **N1 Opening flush limit.** Overnight sellers (retail stop orders, foreign reaction to the night) clear in the opening
  auction and the thin first hour; a limit well below the prior close buys from them and the gap-fill back to the prior
  close is 1.5-2 dATR (about 3-5% on a liquid name), several times the cost. Signal: the first bar closes at or below
  pc x (1 - a·dATR). Order: buy limit L = pc x (1 - b·dATR), live from the next bar to s1end of the same day. Stop L x
  (1 - s·dATR). Target pc. Time exit: auction of session-day 2 (entry day = 1). Versions (a, b, s, exit day):
  N1a (1.0, 1.5, 0.75, 2), N1b (1.0, 2.0, 1.0, 2), N1c (0.5, 1.0, 0.5, 2), N1d (1.0, 2.0, 1.0, 5). Planned R:R 2.
- **N2 Lunch-break washout.** Margin calls and stop-losses are executed into session 1; the lunch break lets the book
  refill and session 2 opens with dip buyers; a falling index (M) marks forced, not stock-specific, selling. Signal at
  s1end close: close <= pc x (1 - 1.5·dATR), close in the lowest 30% of the day's range so far, and (unless stated)
  M <= -1.0%. Entry: market at s2first open (N2a, N2c, N2d) or a buy limit at s1end close x (1 - 0.5·dATR) live through
  lastc of that day (N2b). Stop: the day's low so far x (1 - 0.5·dATR). Target entry + 2R (N2d: 3R). Time exit: auction
  of session-day 3. N2c drops the M condition.
- **N3 Heavyweight overreaction.** In a falling market, benchmark and foreign baskets sell the heaviest names regardless
  of price; local institutions buy large caps back (round 12: the most liquid names trend least); a limit 2 dATR below
  the prior close earns a 2 dATR rebound target. Signal: first continuous bar of the day (not first, not auction) whose
  close <= pc x (1 - 1.25·dATR) with M <= -1.0%. Order: limit L = pc x (1 - 2.0·dATR) live to lastc of that day. Stop
  L x (1 - 1.0·dATR). Target L x (1 + 2.0·dATR) (N3d: 3.0, R:R 3). Time exit: auction of session-day 3. N3a U20;
  N3b U60; N3c U20 without the M condition; N3d U20.
- **N4 Day after a limit-down.** Margin calls on a stock that closed near the lower limit are executed at the next
  morning's open; a resting limit below that close takes the forced flow and the bounce of 2 dATR covers costs. Signal:
  a session close <= pc x (1 - 6.5%). Order for the next session: limit L = close x (1 - e) live first..s1end, N4a
  e = 3%, N4b e = 5%; N4c buys the next open at market. Stop L x (1 - 1.0·dATR) (N4c: entry x (1 - 1.0·dATR)), target
  L x (1 + 2.0·dATR) (R:R 2). Time exit: auction of session-day 3.
- **N5 Closing strength overnight.** Retail (the main trader of low-priced IDX names) reads the end-of-day gainers and
  sends market orders into the next pre-opening auction; buying in the last continuous bar and selling the next open
  or first hour captures that opening demand, if the overnight move is larger than ~1%. Signal at the close of the bar
  before lastc: day return so far >= +4% and close >= 99.5% of the day's high so far. Entry: market at lastc open.
  Stop entry x (1 - 3%) (needed for sizing; active from entry). N5a exit at the next session's first-bar open; N5b a
  target entry x (1 + 3%) live until s1end of the next session, else exit at the s1end close - 1 tick; N5c = N5a with
  price < Rp 1,000; N5d = N5b with day return >= +2.5·dATR instead of 4%.
19 versions in all. No other version is run on the design data unless logged below as a deviation with its count.

## Changes to the 8 existing hourly strategies (16 versions)
Parents run exactly as the Tester runs them (`kind: intraday`: hard cap 15 sessions = 15 x bars a day, soft exit on
the first close in profit from 5 sessions) through `edgewise.strategies` signals, on U60.
- **L (lower entry):** a buy limit at the signal close - 0.5 x ATR(14) (hourly), rounded down, live for one session's
  bars (7 live, 6 Kaggle); stop and target prices stay at the signal's (stop = signal close - 3 ATR), so the R:R grows.
- **T (target):** the soft time stop is removed and a resting target at entry + 3R is added (same 3 ATR stop, same
  trend exit, same 15-session cap). Planned R:R 3.
Not repeated (round 5): break-even at 1R, a higher confluence floor, partial exits.

## Design selection (design A and B only)
Per version: per-signal mean R (unfilled = 0), filled-trade stats, demo account (`batch.demo_account`, Rp 100 m,
risk.yaml) per window, controls (below, 50 replicates in design).
- New family finalist: mean R > 0 in A and in B, PF >= 1.2 on A+B fills, demo return > 0 in A and B, and per-signal
  mean R above both controls' means in A and B. Best version per family by demo return (A + B summed), then drawdown,
  then win rate. At most 3 families go to the holdout, ranked the same way. Zero is allowed.
- Change finalist: demo return above its parent's in A and in B, and filled trades a year >= 2/3 of the parent's in
  both. At most 3, ranked by the demo gain (A + B). Zero is allowed.

## Holdout (H): one look per finalist, all named in `finalists.json` before the look
Pass rule (the brief's, made stricter where stated):
1. per-signal mean R > 0 and the day-clustered bootstrap (2,000 resamples of signal days) 5th percentile > 0;
2. profit factor >= 1.3 on filled trades;
3. >= 100 filled trades, or the report says why fewer;
4. mean R > 0 at 2x costs;
5. mean R > 0 without the best 5% of stocks (by total R);
6. no single half-year carries it: positive after removing the best of 2021H2, 2022H1, 2022H2+2023-01;
7. beats both controls: per-signal mean R above the 95th percentile of 200 replicate means of (a) random bars of the
   same stock inside the rule's regime (U60 membership, same session role, and the M condition where the rule has
   one), from the same window, any month, and (b) the same bar on a random other stock in the universe that day; the
   control orders use the same geometry (limit, stop, target, time exit) computed from the control stock's own pc and
   dATR (for the parents: its own ATR, exit rule and time stops).
A change counts only if, on H, it raises the demo return over its parent and keeps >= 2/3 of the parent's filled
trades a year; it is recommended only if it also meets rules 1-7. Targets reported, never forced: win rate > 60%,
planned R:R >= 2, mean net >= 3% a trade (and the share of trades reaching +3% net).

## Reported per cell
Signals, fills and fill rate, trades a year, win rate and break-even win rate, mean R (per signal and per fill), mean
net %, share >= +3% net, planned R:R, PF, demo return and max drawdown, by-year, without the best 5% of stocks, 2x
costs, size flags, controls.

## Deviations (logged 2026-12-11, after the design runs, before the holdout look)
1. Data, not a rule: value20 is computed on each source's own hourly-day calendar, so U60 exists only once 15
   sessions are known: from about 2024-12-24 in A and 2020-05-07 in B (about three weeks of each design window lost).
2. Tooling: `app_daily_value` first called `load_ohlcv` for 43 Kaggle codes missing from the app's daily cache, which
   tried Yahoo (all failed, nothing was written to `data/cache`). It now reads the cache only.
3. Measurement note, no rule change: a resting limit that fills by a gap-through just above its stop gets a tiny
   fill-to-stop distance and a huge R (one N4a B trade: SMGR +42.5R). The engine has the same convention. It changes no
   selection here (every N version failed window A), and the holdout finalists use market entries only.
4. Design selection result (select_finalists.py, written to finalists.json before the look): no new family qualifies;
   change finalists `rsi2-snapback|T` and `gap-down-reversal|T` (the only two of 16 that beat their parent's demo
   return in both A and B and kept >= 2/3 of its trades). Versions run on design data: 19 new + 16 changes + 8 parents.
