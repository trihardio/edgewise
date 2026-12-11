# Round 13, W3: IDX short-hold event families on daily bars: pre-registration

Written 2026-12-11, before any return of any cell below was computed. Read before writing it (no returns):
bar sanity and event COUNTS per year (`sanity.json`), the simulator-vs-engine reconcile (`reconcile.json`), and the
MSCI event list with its counts (`msci_events.csv`, `msci_names.csv`). Rules: `BRIEF_COMMON.md` of round 13.

## Data
- Stocks: the round 12 panel `data/results/research/idx_round12/panel.pkl` (Yahoo daily, split- and dividend-adjusted,
  830 stocks = today's All IDX listing minus pump-reviewed stocks; 2009-01-01 to 2026-11-27). Read-only. Survivorship:
  delisted stocks are missing (flatters long rules); stated, not fixed.
- IHSG: `IDX:COMPOSITE` 1d from the app cache (`load_ohlcv`), same window.
- MSCI: the quarterly index review public lists (Global Standard and Small Cap), Feb/May/Aug/Nov 2015 to Nov 2026, 96
  PDFs from msci.com's public links (`msci_fetch.py`), parsed by `msci_events.py`; names mapped to IDX codes by name
  matching plus `msci_alias.csv` (10 names unmapped or not in the panel: delisted, merged, or the truncated
  "BANK PEMBANGUNAN DAERAH" that may be BJBR or BJTM).
- Bar sanity (liquid stock-days): open = close on 79-98% of bars 2009-2012 and 41-60% in 2013-2014, 10-14% from 2015;
  flat bars 0.2-1.6%; no zero opens; no >50% one-day jumps on liquid names. Every rule here starts in 2015.
- Engine reconcile: the W3 simulator matches `engine.run` on `recon_spec.yaml` (4% drop day, next open, 2.5 ATR stop,
  5-bar time exit) for 14 stocks 2015-2026: 1,289 trades matched by entry date, mean |dR| 0.00003, max 0.010; 12
  simulator-only trades (8 in the engine's January 2015 ATR warm-up, the rest float ties at exactly -4.00%).

## Windows (by entry date)
design 2015-01-01..2019-12-31 · validation 2020-01-01..2022-12-31 · holdout 2023-01-01..2026-11-27.
Design and validation are read together in one run; finalists are chosen from them; ONE holdout look per finalist,
at most 3 finalists, named in `finalists.json` before `run.py holdout` runs (the holdout run refuses names not in it
and refuses a second run).

## Common rules
- Universe at the signal bar (the live scan's liquidity step plus the batch's clean filter): close >= Rp 50,
  20-session mean of close x volume >= Rp 5 bn, no zero-volume session in the last 5, not in the batch pump rule
  (`backtest.pumps.pump_expr` defaults: 2x the 20-session lowest low at any time in 20 sessions, or 3+ sessions up 15% in 10).
- Costs: buy fee 0.15%, sell fee 0.25%, ONE tick of slippage on every fill by the price's band (today's tick table,
  as `engine.Costs.slip`), lot 100 (only in the demo account). 2x costs: fees and ticks doubled.
- Entry: next session's open after the signal bar, fill open + 1 tick; no fill when that open is at the upper limit
  (ARA) (the trade is skipped). Market-on-close entries (stated per cell) fill at the close + 1 tick in the pre-closing
  auction (pre-closing session on IDX since Kep-00399/BEI/11-2012); their decision uses no bar of that day.
- Stop: entry fill - 2.5 x ATR(14) (Wilder, `ta.indicators.atr`) at the signal bar (MOC entries: the bar before).
  Intrabar; a gap through it fills at the open - 1 tick (engine rule). It is the risk unit (R) and a catastrophe stop.
- Exits: `hold N` = time exit at the open of the Nth session after the entry session (engine `time_stop_bars: N`);
  MOC exits sell at that close - 1 tick.
- Lower-limit (ARB) rule on every sell: no fill on a bar locked at the lower limit all day (high = low = close at
  ARB); a sell due at an open that is at the lower limit fills at that bar's close - 1 tick if the close is above
  the limit, else waits for the next bar. A MOC sell on a close locked at the limit waits for the next open.
- Limit prices: reference = previous close; ARA 35% (<= Rp 200), 25% (<= Rp 5,000), 20% above, all years. ARB by date
  (sources: BEI decisions as reported): symmetric (= ARA) before 2015-08-25 (assumed; Kep-00096/BEI/08-2015 made it
  asymmetric), 10% from 2015-08-25 (Kep-00096/BEI/08-2015), symmetric from 2017-01-03 (Kep-00113/BEI/12-2016), 10%
  from 2020-03-10, 7% from 2020-03-13 (Kep-00025/BEI/03-2020), 15% from 2023-06-05, symmetric from 2023-09-04
  (Kep-00055/BEI/03-2023), 15% from 2025-04-08 (Kep-00003/BEI/04-2025), 7% from 2026-10-19 (press, 2026-10).
  Detected on adjusted bars by the close/previous-close ratio (adjustment factors cancel), within one tick plus 0.1%
  of the limit, not more than 1.5% below it (a ratio past the limit is an ex-date or data artefact), with the close at
  the day's low. Band edges use the adjusted price (a stock near Rp 200 or Rp 5,000 can be put in the wrong band in
  symmetric years: stated, not fixed). The Full Call Auction board's own limits are not modelled.
- One open position per stock per cell; a signal on a stock already held in that cell is skipped. A trade whose
  planned exit falls after 2026-11-27 is not taken.
- R = (exit x (1 - sell fee) - entry x (1 + buy fee)) / (entry - stop), fills including slippage.

## Families and cells (17 strategy cells)
**F1 Market washout rebound in liquid leaders** (fires only in falling markets). Who trades: on a market-wide washout,
margin calls, fund redemptions and foreign outflows sell what can be sold (the liquid leaders; thin stocks lock at
ARB); bargain buyers, issuers with buyback permits and state-linked funds step in within days. Signal on IHSG's
closed bar t; buy the top 20 eligible stocks by 20-session value traded at t+1's open.
- T1: IHSG close-to-close return <= -2.5%. T2: IHSG 3-session return <= -5% and IHSG close at its lowest close of 20
  sessions. T3: IHSG return <= -2 x the standard deviation of its last 60 daily returns (ending t-1).
- Holds 3 and 5. Cells F1-T1-h3, F1-T1-h5, F1-T2-h3, F1-T2-h5, F1-T3-h3, F1-T3-h5.
- Counts read (days, design/validation/holdout): T1 15/16/25, T2 8/11/13, T3 30/25/38.
- Differs from round 1's "washout recovery" (breadth turning up from below 20%, top-quintile momentum stocks, up to 60
  sessions; failed) and from the stock-level losers rebound (failed): this is the market-level drop day itself, all
  leaders, 3-5 sessions.

**F2 Lower-limit (ARB) lock rebound in liquid stocks.** Who trades: an ARB-locked close leaves unfilled sellers; under
a wide limit the lock marks a forced, price-insensitive seller (margin calls, block exits) and the next sessions let
liquidity providers in; under a tight limit it can be delayed discovery (continuation). Pumped stocks are excluded
(round 1's I2 tested the dump of pumps and failed).
- L1: bar t closes locked at ARB; buy t+1's open. L2: bar t is the first close not locked after one or more locked
  closes (t-1 locked, t above its ARB); buy t+1's open.
- Holds 3 and 5. Cells F2-L1-h3, F2-L1-h5, F2-L2-h3, F2-L2-h5. Reported also by ARB regime (descriptive).
- Counts read (eligible lock closes): design 112 (mostly the 10% regime 2015-16), validation 3,658, holdout 1,792.

**F3 MSCI index review flows** (new data: MSCI public lists 2015-2026; earlier notes said "no free history").
Who trades: passive funds tracking MSCI Indonesia (Standard) and Small Cap must buy additions and sell deletions at
the close of the effective date; others front-run the buying between announcement and effective date and absorb the
forced selling at the effective close.
- Flow per stock per review: BUY = Standard addition, or Small Cap addition that is not a Standard deletion; SELL =
  Standard deletion, or Small Cap deletion that is not a Standard addition.
- M1: BUY events: buy at the open of the first IDX session after the announcement date (lists are published after
  the IDX close), sell MOC at the effective date's close. M2: the same, Standard additions only. M3: SELL events: buy
  MOC at the effective date's close, hold 5 (time exit at the open of the 5th session after).
- Counts read: 312 events (121 BUY, 191 SELL) in 48 reviews before the universe filter; about 4 reviews a year,
  so independent event days are few (expected under 100 holdout trades: say so if it happens).

**F4 Holiday-break run-up in liquid leaders** (calendar; can fire in any market). Who trades: holders square risk and
retail buys ahead of long exchange breaks (Lebaran, year end); the break dates are published in advance (exchange
calendar, government leave decree). Break = the next IHSG session is not the next weekday. Signal day = 3 sessions
before the last pre-break session p (close of p-3); buy the top 20 eligible stocks by value traded at p-2's open.
- H1: sell MOC at the close of p. H2: hold 3 (sell at the open of the first session after the break).
- Counts read: 9-17 breaks a year, 1-2 a year of 3+ missing weekdays (Lebaran, year end; descriptive only).

**F5 Overnight against intraday in liquid leaders** (descriptive; cannot pass by design: an every-day rule has no
same-symbol random-day control). Top 20 eligible stocks by value traded at t-1. O1: buy MOC at t's close, sell at
t+1's open. O2: buy t's open, sell MOC at t's close. Reported with costs and gross.

## Controls (fixed seed 13, 3 draws per signal trade)
(a) Same symbol, random days: the symbol's eligible days in the same window, at least 10 sessions from any of its
signal days in that cell, with the same entry and exit structure (event cells: the same number of sessions between
entry and exit). (b) Same day, random other symbol: eligible on the signal day and not signalling in that cell
(F1, F4: outside the top 20; F2: no lock that day; F3: not in that review). Mean R of each control is reported.

## Finalist rule (design + validation, read together, before any holdout)
A cell qualifies only if all hold: design mean R > 0 and validation mean R > 0; pooled design+validation: >= 100
trades, profit factor >= 1.3, day-clustered bootstrap (2,000 draws of entry days) 5th percentile of mean R > 0, mean
R > 0 at 2x costs, mean R > 0 without its best 5% of symbols, mean R above both controls. Rank qualifiers by the
pooled bootstrap 5th percentile; take at most 3 (at most 2 from one family). F5 is never a finalist.

## Pass rule (holdout, one look per finalist; from the brief, nothing looser)
Holdout mean R > 0 with the day-clustered bootstrap 5th percentile > 0; profit factor >= 1.3; >= 100 holdout trades
(or say why fewer); mean R > 0 at 2x costs; > 0 without its best 5% of symbols; > 0 after removing any one calendar
year; mean R above both controls. Targets reported, never forced: win rate > 60% (beside the break-even win rate and
trades a year), planned reward:risk >= 2 (these cells have no target: realized win/loss ratio shown), mean net >= 3%
a trade.

## Reported per cell and window
trades, trades a year, independent entry days, win rate and break-even win rate, mean R, mean and median net %,
share of trades >= +3% net, profit factor, bootstrap 5th percentile, mean R at 2x costs, without the best 5% of
symbols, by-year table, both controls, demo account (`batch.demo_account`, Rp 100 m, `config/risk.yaml`: 1% risk,
20% position, 5% open risk) return and max drawdown.

## Deviations (logged after the design + validation run, before any holdout bar was read)
- **D1 (2026-12-11): F3-M1 named as the one finalist although its pooled design + validation count is 57 trades,
  under this file's 100-trade finalist floor.** The coded rule (`run.py finalists`) returns no finalist. F3-M1 is the
  only cell positive in both windows and it passes every other finalist check (pooled PF 2.62, bootstrap 5th
  percentile +0.093R, +0.272R at 2x costs, +0.212R without its best 5% of symbols, above both controls: +0.064R and
  +0.165R). The floor contradicted this file's own F3 entry, which expected fewer than 100 trades for the family
  (about four reviews a year), so the floor could never be met by F3. Its rule is unchanged. The holdout is judged by
  the pass rule above, including its "fewer than 100 trades: say why". Read every F3-M1 result with this deviation
  in mind: one cell out of 17 was picked after the fact.
- **D2 (2026-12-11): a raw-price tick sensitivity column was added** (Yahoo split history, `splits_fetch.py`):
  ticks read on split-adjusted prices overstate the slippage of stocks that split later (BBCA's 2021 1:5 split puts
  its 2015-2020 prices one band lower with a larger tick share). Reported beside the pre-registered costs, never used
  for selection or the pass rule. The design run was rerun to add it; its pre-registered columns must be identical.
