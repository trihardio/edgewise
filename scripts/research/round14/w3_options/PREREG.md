# W3 pre-registration: selling defined-risk option premium on BTC and ETH (Deribit)

Written 2026-12-11, before any profit-and-loss number was computed. Later changes go under "Deviations" at the
bottom with the reason; nothing here is edited silently. Lead's brief: `../BRIEF_COMMON.md`; method from
`../../idx_round13/BRIEF_COMMON.md`.

## Question
Does selling defined-risk premium (put credit spreads, call credit spreads, iron condors) on Deribit BTC and ETH
options make money after real costs, by regime, and can Rassam paper-trade it? A high win rate and a crash tail are
both expected; both are reported.

## Data (all free, public, no key) and what was found before this prereg
| Source | Use | Span found |
|---|---|---|
| Deribit `public/get_delivery_prices` (btc_usd, eth_usd) | settlement of every expiry; the 08:00 UTC index fixing | 2016-03 on (daily continuity checked in the data notes) |
| Deribit `public/get_volatility_index_data` (DVOL, 1h) | implied-vol level at decision time | 2021-03-24 on, both coins |
| Deribit `public/get_tradingview_chart_data` (BTC-/ETH-PERPETUAL, 1h) | spot proxy at hours with no delivery fixing | 2019 on |
| Tardis.dev free first-day-of-month files, `deribit/options_chain/<Y/M/01>/OPTIONS.csv.gz` | the full Deribit option book (bid, ask, bid/ask/mark IV, delta, forward) at 00:00 UTC on the 1st of each month | 2019-06 .. 2026-12 (91 snapshots) |
| history.deribit.com `get_last_trades_by_currency_and_time`, include_old=true | traded prints (price, mark_price, iv, index_price) | **only from 2024-11-21 00:00 UTC** (earlier windows return no trades by currency or by instrument; checked 2026-12-11) |
| `../regimes_crypto.csv` | shared regime label (BTCUSDT daily); ETH trades use the BTC label | 2018 on |
| Deribit Fees page (support.deribit.com, "Fees", read 2026-12-11) | fees | see Costs |

The prints do not reach the design period, so the design period cannot be priced from prints. Two engines:

- **Engine Q (real quotes).** Entry at the Tardis snapshot, 00:00 UTC on the 1st of each month, 2019-06 .. 2026-11.
  Short legs filled at the real quoted **bid**, long legs at the real quoted **ask**. Strikes = the listed strike whose
  Deribit delta is nearest the target (wing strictly further out of the money than the short). Expiry = the listed
  expiry nearest the tenor (7d: 4-10 days; 28d: 21-38 days). Hold to expiry only (no intermediate quotes).
  No model anywhere in engine Q.
- **Engine M (model, weekly).** Entry every Friday 08:00 UTC from 2021-04-02 (first Friday after the first
  snapshot that has a DVOL) to the last Friday whose expiry is on or before 2026-12-11. Black-76 on the forward,
  r = 0. IV of a leg = DVOL (hourly candle closing at 08:00) x k(side, |delta|, tenor), where k = the mark-IV / DVOL
  ratio measured on the Tardis snapshots (mark IV interpolated at fixed deltas and tenors), median of the last 3
  snapshots taken strictly before the entry (no lookahead). Forward = spot x exp(basis x T), basis = median annualised
  log(forward/spot) of the last 3 snapshots (expiries 3-60 days). Half-spread per leg = median quoted
  (ask-bid)/2/mark of the last 3 snapshots, by coin, |delta| bucket and tenor bucket. Strikes rounded to the listed
  grid (BTC 250/500/1000 below 10k/30k/above; ETH 5/10/25/50 below 300/800/2000/above; wing at least one step
  further out than the short). Daily marks for management at 08:00 UTC with the same model and spot = that day's
  delivery fixing (perpetual's 08:00 open where no fixing exists).
- **Model check.** Engine M is also run at every snapshot time with the PREVIOUS snapshots' calibration and the DVOL of
  that hour, and its credit is compared with engine Q's real credit for the same structure (ratio, by tenor and coin).
  If the model credit is richer than real by more than 10% on median, engine M credits are scaled down by the measured
  ratio for every result, and that is reported.
- **Prints check (2024-11 on).** Effective half-spread paid by takers = |price - mark_price| / mark_price of prints
  in the hour after Friday 08:00, by |delta| bucket; reported beside the quoted half-spread engine M uses. If prints
  show a wider effective half-spread than the quoted median, the wider number is used for 2024-11 on and reported.

Bookkeeping in USD (a USD-margined trader): premium in coin x index at entry; settlement pays intrinsic in USD at the
delivery price. Collateral is not modelled (defined risk; the max loss is reserved).

## Costs (Deribit Fees page, read 2026-12-11; standard tier)
- Options trading fee 3 bp of the underlying per contract, maker and taker alike, **capped at 12.5% of the option
  price**: fee per leg = min(0.0003 x S, 0.125 x leg price). Charged on every leg at entry and on every leg of an
  early close. The page's combo discount (the cheaper direction's legs pay zero) is **not** used in the base case
  (the paper broker cannot assume combo fills); it is reported as a sensitivity.
- Delivery fee for BTC/ETH options (non-daily): 0.015% of the underlying, never above 12.5% of the option's value:
  per in-the-money leg at expiry, min(0.00015 x S_T, 0.125 x intrinsic). Out-of-the-money legs pay nothing.
- Spread: engine Q pays the real quoted spread; engine M pays the measured half-spread per leg on entry and on any
  early close; settlement at expiry has no spread.
- Stress: **2x costs** = 2x fees and 2x half-spread together (engine M; engine Q doubles fees and adds one extra
  half-spread per leg). Also reported: 2x spread alone.
- Fee level is today's: the 2019-2020 options fee was higher (0.04%, Deribit cut it to 0.03% in 2020); the 2x stress
  covers it.

## R
1R = the structure's maximum loss per unit at expiry = max(put width, call width) - credit + entry fees + the worst
delivery fees (both legs of the losing side in the money). Every result is in R. Sizing for the paper route: units =
0.25% x equity / 1R. An early close can lose slightly more than 1R (spread and fees on the way out); that is kept.

## Structures, parameters, versions (stage 1: 34 versions; stage 2: at most 6; cap 40)
Notation: PCS = put credit spread, CCS = call credit spread, IC = iron condor (PCS + CCS, one trade).
Deltas "short/wing" are |delta| at entry. Tenor 7d = the next Friday's 08:00 expiry; 28d = 28 days (paper: the listed
Friday expiry nearest 28 days, 21-35). Management: hold = to expiry; TP50 = close at the daily 08:00 check when the
cost to close (at the ask of shorts and bid of longs, plus fees) is at most 50% of the credit; SL2x = close when the
loss would be at least 2x the credit (cost to close >= 3x credit); daily checks only, gaps are taken as they come.
Filters (decided with data closed at 08:00 UTC of entry):
- F0 always.
- F1 VRP: DVOL(08:00) - RV30 > 5 vol points; RV30 = std of the last 30 daily log returns of the 08:00 fixings up to
  the entry fixing, x sqrt(365) x 100.
- F2 rich IV: DVOL(08:00) at or above the median of its own daily 08:00 values over the previous 365 days (at least
  90 days of history).
- F3 regime switch: bull -> PCS, bear -> CCS, mixed -> IC (label of the last closed daily bar, i.e. the day before).
- F4 one side in its regime: CCS only in bear; PCS only in bull.
- F5 = F3 and F1.

| # | Structure | Short/wing | Tenor | Filter | Management |
|---|---|---|---|---|---|
| V01 | PCS | 0.20/0.05 | 7d | F0 | hold |
| V02 | CCS | 0.20/0.05 | 7d | F0 | hold |
| V03 | IC | 0.20/0.05 | 7d | F0 | hold |
| V04 | PCS | 0.20/0.05 | 28d | F0 | hold |
| V05 | CCS | 0.20/0.05 | 28d | F0 | hold |
| V06 | IC | 0.20/0.05 | 28d | F0 | hold |
| V07 | IC | 0.10/0.03 | 7d | F0 | hold |
| V08 | IC | 0.30/0.10 | 7d | F0 | hold |
| V09 | IC | 0.10/0.03 | 28d | F0 | hold |
| V10 | IC | 0.30/0.10 | 28d | F0 | hold |
| V11 | IC | 0.20/0.05 | 7d | F0 | TP50 |
| V12 | IC | 0.20/0.05 | 7d | F0 | SL2x |
| V13 | IC | 0.20/0.05 | 7d | F0 | TP50+SL2x |
| V14 | IC | 0.20/0.05 | 28d | F0 | TP50 |
| V15 | IC | 0.20/0.05 | 28d | F0 | SL2x |
| V16 | IC | 0.20/0.05 | 28d | F0 | TP50+SL2x |
| V17 | PCS | 0.20/0.05 | 28d | F0 | TP50 |
| V18 | PCS | 0.20/0.05 | 28d | F0 | TP50+SL2x |
| V19 | IC | 0.20/0.05 | 7d | F1 | hold |
| V20 | IC | 0.20/0.05 | 28d | F1 | hold |
| V21 | IC | 0.20/0.05 | 7d | F2 | hold |
| V22 | IC | 0.20/0.05 | 28d | F2 | hold |
| V23 | switch | 0.20/0.05 | 7d | F3 | hold |
| V24 | switch | 0.20/0.05 | 28d | F3 | hold |
| V25 | CCS | 0.20/0.05 | 7d | F4 bear | hold |
| V26 | CCS | 0.20/0.05 | 28d | F4 bear | hold |
| V27 | PCS | 0.20/0.05 | 7d | F4 bull | hold |
| V28 | PCS | 0.20/0.05 | 28d | F4 bull | hold |
| V29 | switch | 0.20/0.05 | 7d | F5 | hold |
| V30 | switch | 0.20/0.05 | 28d | F5 | hold |
| V31 | PCS | 0.20/0.05 | 7d | F1 | hold |
| V32 | CCS | 0.20/0.05 | 7d | F1 | hold |
| V33 | PCS | 0.20/0.05 | 28d | F1 | hold |
| V34 | CCS | 0.20/0.05 | 28d | F1 | hold |

Stage 2 (at most 6): combinations of the best design-period filter with the best design-period management for the
best design-period structure and tenor, chosen from DESIGN numbers only and written to `stage2.md` before any
validation number is computed.

Each version runs on BTC and ETH as one book (each coin also reported alone). Engine M is the primary result for
every version; engine Q runs every hold version as the real-quote check (management versions cannot be run there).

## Split and cells
- Design = entries before 2023-01-01 (engine M 2021-04 .. 2022-12; engine Q 2019-06 .. 2022-12).
- Validation = entries from 2023-01-01 to the last expiry on or before 2026-12-11.
- Cells inside each: bull, mixed, bear (shared label of the day before entry). Per bear episode (`../episodes.csv`
  crypto rows plus the lead's 2026-12-04 .. 2026-12-11 stub): result of entries inside it.

## Controls
1. **Random dates in the same regime** (engine M): 200 draws; each draw takes, per regime cell, as many entry days as
   the version has, uniformly from all calendar days of the same period with the same regime label, enters at 08:00
   with the same structure, tenor (7 or 28 calendar days, settled at that day's 08:00 fixing), management and costs.
   "Beats" = the version's mean R is above the median of the draws' mean R (percentile reported).
2. **Always-sell baseline**: every filtered version is compared with its F0 parent (same structure, deltas, tenor,
   management; switch versions against V03/V06). "Beats" = higher mean R in the same period.

## Statistics
Per cell: trades, trades a year, independent entry days, win rate (P&L > 0) and break-even win rate
(avg loss / (avg win + avg loss)), mean R, profit factor, worst trade, max drawdown of a demo account (100,000 start,
compounding, risk 0.25% and 1% of equity a trade at entry, overlapping positions allowed, realised at exit), by-year
table, 2x costs, 2x spread, worst rolling 3 calendar months (sum of R by exit month), each bear episode, without the
best 10 entry weeks, each coin alone, combo-fee sensitivity. Bootstrap: 5,000 resamples of entry-week clusters (7d);
for 28d, blocks of 4 consecutive entry weeks (overlapping positions share a block).

## Pass rule (the lead's, tightened where marked)
Design: >= 30 trades and >= 20 independent entry days; mean R > 0 with the clustered bootstrap 5th percentile > 0;
profit factor >= 1.2; mean R > 0 at 2x costs; beats both controls.
Validation: >= 30 trades and >= 20 entry days; mean R > 0; mean R > 0 at 2x costs; profit factor >= 1.1; positive
without the best 10 entry weeks; **each coin positive** (replaces "without the best 3 coins", which cannot apply to
two coins; stricter); beats the in-regime random control; positive in at least half of the validation episodes it
traded in; **and (tightened) engine Q's real-quote result for the same hold structure is positive in validation**
(for management versions, the engine Q result of the hold parent is reported, not required).
Finalists: at most 3, chosen on DESIGN results only (ranked by design mean R among versions that pass design).
Versions tried are reported beside every finalist. Targets reported, never forced: win rate > 60% with break-even
beside it; planned reward:risk (credit / max loss) is reported and will be far below 2 by construction.

## Paper route
A finalist that passes both stages goes to paper per `../BRIEF_COMMON.md` C (0.25% risk a trade, stop at -5R or 30
trades below 0R, promote at 30+ trades at +0.15R). `PAPER_SPEC.md` says what the paper broker needs. No src/ edits.

## Deviations
**D1 (2026-12-11, before any P&L was computed): the Tardis snapshots are unavailable; engine Q is replaced.**
After 3 monthly files (2019-06, 2019-07, 2019-08) Tardis answered HTTP 429 with the body "This account has reached
its data transfer limit." and retryAfterSeconds 2,591,289 (30 days). The free sample is metered per requester; it is
not worked around. Consequences, fixed now:
- **k (smile / DVOL) and half-spreads are calibrated from the Deribit prints** (hour after each Friday 08:00 UTC,
  2024-11-22 .. 2026-12-11, 216 coin-Fridays): per print, mark IV = trade IV + (mark_price - price) / (phi(d1) sqrt T)
  (vega adjustment to the mark); forward per expiry from put-call parity on the marks of calls and puts at the same
  strike in the hour (F = K / (1 - (mark_call - mark_put))); |delta| from the forward and the mark IV; per expiry the
  out-of-the-money mark IV is interpolated at the delta grid (flat beyond the traded deltas) and in tenor; k = IV /
  DVOL at 08:00. **Engine M uses ONE pooled k table per coin (median over all Fridays) for every year, 2021-2026.**
  For 2021-2024 this is an assumption (no option prices of that time are available to this study for free): the
  smile's shape relative to DVOL is taken as stable. It is checked three ways: (i) k by regime and by half-year
  inside 2024-11..2026-12; (ii) the 3 Tardis snapshots of 2019 against a VIX-style 30-day index computed from the
  same snapshot (method validated on today's live book against today's DVOL); (iii) the **credit haircut that takes
  each version's mean R to zero** is reported, so the reader sees how much richer than real the model may be before
  the result flips.
- **Half-spread = effective half-spread of the prints** (|price - mark_price| / mark_price, median by coin, |delta|
  bucket, tenor bucket, pooled). Older years probably had wider spreads; the 2x-spread stress covers part of that.
- **Forward basis in engine M = trailing 7-day mean of Deribit perpetual funding (interest_8h x 3 x 365)**, known at
  entry, checked against the parity forwards of 2024-11 on.
- **Engine Q is replaced by engine P (prints-priced)** for Fridays 2024-11-22 .. 2026-12-04: each leg priced from
  the expiry's own mark-IV smile of that hour (interpolated in log-moneyness between traded strikes; a leg whose
  strike lies more than one strike step outside the traded range on its side is not priced and the trade is
  skipped and counted), parity forward, filled at mark -/+ that Friday's effective half-spread bucket, settled at the
  delivery fixing. No DVOL, no k. It runs every hold version (filters as in engine M) in validation only. The
  tightened validation condition now reads: **engine P's mean R for the hold structure is positive** (2024-11 ..
  2026-12). The model check becomes: engine M vs engine P credit on the same Fridays.
- Engine Q survives only as the 2019 smile-shape check in (ii) above; the 3 snapshots are too few to trade.

**D2 (2026-12-11, bug fix before any engine P P&L was read):** engine P chose the 28-day expiry with the tenor
measured from mid-hour (08:30), so the third weekly Friday (exactly 21 days from 08:00) fell to 20.98 days and was
excluded; 28d trades were priced on only 42-47% of Fridays. Fixed to measure from the 08:00 decision (as the prereg
says); P was rebuilt. Only trade counts had been looked at.

**D3 (tooling):** the per-worker skip counter in engine P accumulated across jobs, so its counts were wrong and the
file was deleted; coverage is reported as priced trades per eligible Friday instead.

**D4 (live listing, found while writing the paper spec):** Deribit lists weekly expiries only about three Fridays
ahead plus month-ends (checked with `get_instruments` 2026-12-11: 18 Dec, 25 Dec, 1 Jan, then 29 Jan). A 28-day
Friday is usually NOT listed, so the 28d versions are, in practice, 21-day trades or month-end trades. Engine M models
exactly 28 days; engine P uses the listed expiry nearest 28 days in 21-35. No finalist decision depends on this
(the finalist that passes is 7d).
