# Round 14, workstream W4: IDX closing-auction markdown. Pre-registration (written 2026-12-11, before any result of a new version was computed)

Owner: Rassam. Paper only. Rules: `scripts/research/round14/BRIEF_COMMON.md` and, unchanged, `scripts/research/idx_round13/BRIEF_COMMON.md`.
Parent: round 13 W5 family F2 "closing-print markdown reversal" (`scripts/research/idx_round13/w5_minutes/`). Parent result: it died at its
design stage (m=1: 2,010 trades, -0.84R; m=3: 411 trades, -0.166R, gross +0.49% a trade, both design entries 2021-11-01..2022-06-30); no holdout look
was taken, so F2 has NO failed held-back look. This is a new design (percent thresholds, wider targets, a declared fill model), not a rerun.
The parent's m=1..3 design numbers were known to the author of this note; that window is design data here, as the lead ruled.

## What was read before this file (disclosed, none of it is an outcome of a new version)
- Round 13's report and F2 code; BRIEF files; IDX's own pages and dated news (sources below).
- Counts only, from `look2.py` (no returns): events per markdown threshold, their share fillable under the volume gates, closing-structure sanity (`sanity.json`).
- The replication of round 13's F2 rule on my pipeline (`reconcile.json`): 2,010 and 411 design trades, identical R to 1e-9 against round 13's `p2_trades.parquet`
  filtered to design dates in code before anything was printed. Round 13's validation-period rows were never read.

## Task 1: can the order fill? (dated sources; quotes under 15 words)
| | Window 2021-11-01..2023-01-06 (pandemic hours, ended 2023-04-02) | Today (read 2026-12-11) |
|---|---|---|
| Continuous session 2 | 13:30:00-14:49:59 (Mon-Fri) | 13:30-15:49:59 Mon-Thu, 14:00-15:49:59 Fri |
| Pre-closing (orders in, then call auction) | 14:50:00-15:00:59 | input 15:50:00-15:59:59, random closing from 15:58, no-withdraw 15:56-15:59:59, matching 16:00:00-16:01:59 |
| Post-closing | 15:01:00-15:15:00 | 16:02:00-16:15:00 |
| Price of a post-closing buy | the closing price, nothing else | the closing price, nothing else |

- Window hours: Kontan, article on the 3 April 2023 normalisation, before/after table: https://investasi.kontan.co.id/news/jam-perdagangan-bei-balik-normal-3-april-simak-rinciannya
  (the "before" column; the normalisation took effect Monday 2023-04-03). The bars agree: last continuous minute 14:49 on 91% of liquid stock-days,
  closing print in the 15:00 bar on 98-99%, post-closing minutes to 15:14 (`sanity.json`).
- Random closing (the closing time drawn within 14:58-15:00) and IEP/IEV (indicative price and volume) started 2021-12-06, five weeks into the window:
  https://mediaasuransinews.co.id/news-in-brief/bei-resmi-luncurkan-4-fitur-baru-sistem-perdagangan-bursa/ (dated 2021-12-07).
- Today: IDX, "Trading hours and mechanism", https://www.idx.id/en/products-services/trading-hours-and-mechanism/ (read 2026-12-11, undated page; the times above
  are its table; `config/markets.yaml` idx.sessions says the same). Live bars confirm it: Yahoo 1-minute BBRI, 2026-12-10, continuous to 15:49, 16:00 bar of
  13.8M shares at 3,010, post-closing minutes 16:02-16:14 at 3,010.
- Matching rules, same IDX page (paraphrased): the pre-closing call matches buys and sells at one closing price by price and time priority; the post-trading session matches them
  continuously at that closing price by time priority, and the page says matching is "fully or partially".
- ARB/ARA: ARB 7% for every price from 2020-03-09 and still so after the 2023-04-03 hours change (https://emitennews.com/news/batasan-arb-tetap-normalisasi-jam-perdagangan-bursa-efektif-3-april-2023;
  round 13: market.bisnis.com 2022-06-17, katadata.co.id 2023-03). ARA 35% (Rp50-200), 25% (>200-5,000), 20% (>5,000). Whole window in one regime; `config/markets.yaml` auto_rejection still lists 7% ARB today.

**Answer.** A buy at the closing price in the post-closing session cannot be assumed to fill: IDX says "fully or partially", by time priority, and only against sellers who show up at that
price. A buy limit entered in the pre-closing call and strictly better than the closing price is matched at the closing price with price priority, so it fills, in full, if its size is small next to the
auction volume. IDX publishes no guarantee for either. So three fill models are pre-registered, each with its own versions, and none is called "the" fill:
- **A, auction limit.** Resting buy limit in the pre-closing call at (the markdown threshold) + 1 tick; fills at the closing print when the print is at least a tick below it. Fill price = print, no slippage.
  Order value Q (below) must be at most **10% of the auction value** (15:00-bar volume x print); a larger order would be only partly matched, so that trade is dropped from the strict set.
- **B, post-closing buy at the print.** Decision after the print is known (the markdown is known), buy at the print in the post-closing session. Fills only if Q is at most **10% of the post-closing value**
  (volume of the 15:01-15:14 bars x print): we are one of the buyers, behind others in the queue, and only sellers who arrive trade. Fill price = print.
- **C, next opening auction.** Market buy at the next day's first-minute open + 1 tick, only if the gap has not already closed by more than half (open + 1 tick <= print + gap/2) and the minute is not locked at ARA. Not volume-gated:
  the 09:00 minute volume is unreliable (Yahoo quirk, BRIEF_COMMON of round 13). Stop and target use the actual fill.
Order value Q = min(0.25% x Rp 100m equity / stop distance in %, 20% x Rp 100m) (paper-route risk, `config/risk.yaml` max_position_pct 20): about Rp 10-20m. The strict set is "trades whose full order fits the gate";
the fill rate (strict / all signals) is reported with every result.

## Data and bar sanity
Kaggle `muamkh/ihsgstockdata` minute bars (Yahoo-sourced), 787 stocks, 2021-11-01..2023-01-06, loaded with `kaggle_bars.minutes`. Prices raw (split-adjusted at pull, not dividend-adjusted); a trade whose next-day open lies outside
[ARB, ARA] of the print (+/- 1 tick) is a corporate action and is dropped and counted. Sanity (`sanity.py` -> `sanity.json`): closing-bar presence and minute, flatness of the print bar, last continuous minute, post-closing volume share, by year and weekday.
A signal needs the closing print in the 15:00 bar exactly (a first bar at 15:01 or later is dropped and counted: the auction bar is missing).
Universe U(d): exactly round 13's (mean value traded over the 20 sessions before d >= Rp 10 bn, prior close >= Rp 100; the live scan's floor is Rp 5 bn). Survivorship: the Kaggle list is the 2023 listing; names delisted before then are missing.

## Splits
Design = signal days 2021-11-01..2022-06-30. Validation = 2022-07-01..2023-01-06 (minute bars never read for an F2 result; the design has 20,677 liquid stock-days with a print, validation 20,002).
**Episodes:** this window holds one bear episode only (2022-12-07..2023-01-06, 23 sessions of 295); 85% of the sessions are bull. The brief's "positive in half of the validation episodes" is replaced by "positive in at least half
of the validation calendar months with 3 or more trades", and the bear stretch is reported on its own. The live regime is bear: this test cannot say much about it.
Optional third look: Yahoo 1-minute bars of the last 7 sessions (2026-12-03..2026-12-11) if they pass bar sanity, descriptive only (a handful of events at most), run after the verdict, never part of it.

## Signal and versions (18, no more; list is closed)
For signal day d (a stock in U(d), print at 15:00): L = close of the last continuous minute (before 14:50), print P, gap = L - P > 0, markdown md = gap / L.
Signal S(X): P <= L x (1 - X/100). Entry fill as the model says. Stop and target on the raw tick grid (stop rounded down, target rounded up), exit path on the 1-minute bars of d+1:
target = resting sell limit, fills when a minute's high is a tick above it, at max(open, target); stop = market, fills at min(open, stop) - 1 tick (a minute that also touches the target counts as the stop);
time exit at market minus 1 tick; no sell fill in a minute locked at ARB; a time exit in a locked minute is flagged and counted.
Exit designs: **D1** target L, stop fill - gap/2 (planned 2R), time exit end of session 1 of d+1 (11:29); **D2** target L + gap/2, stop fill - gap/2 (planned 3R), time exit as D1;
**D3** as D1 but time exit at the last continuous minute of d+1 (14:49); **D4** target L, stop fill - gap (planned 1R), time exit as D1.
| Versions | Entry | X (%) | Exit |
|---|---|---|---|
| A_X15/X20/X25_D1..D4 (12) | A | 1.5, 2.0, 2.5 | D1, D2, D3, D4 |
| B_X15/X20/X25_D1 (3) | B | 1.5, 2.0, 2.5 | D1 |
| C_X15/X20/X25_D1 (3) | C | 1.5, 2.0, 2.5 | D1 (stop = fill - (L - fill)/2) |
X in percent because a tick is 0.2-1% of price across bands, so a tick threshold is not one markdown. Thresholds above 2.5% leave under 50 design events and 19 validation events at 3%: not tested.
A stock holds at most one open trade per version. Round 13's F2 rule (tick thresholds, no volume gate) is replicated for reconciliation only and is not a version.

## Costs
Fees: `config/markets.yaml` idx.fees, buy 0.15%, sell 0.25%. Slippage: one tick (by price band) on every market, stop and time-exit fill and on entry C; none on a resting limit (entries A and B, the target), as round 13.
Lot 100 (Q rounded to lots is not needed for R; Q only gates fills). ARA/ARB as above (a buy at C is blocked in an ARA-locked first minute).
**2x stress** (reported with every number): fees doubled, every slipped fill takes 2 ticks, and the limit fills (entry A and B, the target) take 1 tick. R's denominator stays the 1x planned risk.
R = net pnl / (fill - stop). Net % = net pnl / fill.

## Controls (design and validation, each on its own period's days)
Each control trade copies the real trade's entry model, stop and target distances in %, and exit rule, and uses the SAME fill price rule (print with no slippage for A/B; next open + 1 tick for C), so a control does NOT pay
the extra tick round 13's controls paid. (a) same symbol, a random other day in U(d) with a 15:00 print, outside the signal's own calendar month and **in the same regime label as the signal day** (the in-regime control; the pool falls back to
any label only when empty, counted); (b) same day, a random other symbol in U(d) with a print. 200 draws each (one control trade per real trade per draw); the version must beat the 95th percentile of both draw-mean distributions.
Controls run for the versions that meet the other design gates (and for finalists in validation).

## Statistics
Mean R and day-clustered bootstrap (resample signal days, 2,000 draws, seed 14; p05 reported). Profit factor on R. Win rate with break-even win rate (loss / (win + loss) at the realized mean win and loss in R). Trades a month, share of trades reaching +3% net,
planned R:R, by-year, by-month, by regime label of the signal day (`regimes_idx.csv`), result without the best 5% of symbols (by total R, at least one symbol), at 2x costs, demo-account max drawdown (compounding, trades in entry order, risk 0.25% a trade and 1% a trade, size capped at 20% of equity),
fill rate, time exits locked at ARB, dropped rows.

## Pass rule (the lead's, adopted; stricter where marked)
**Design (all):** trades >= 30 **and** event days >= 20 (stricter: both); mean R > 0 with bootstrap p05 > 0; profit factor >= 1.2; positive at 2x costs; mean R above the 95th percentile of both controls.
**Finalists:** at most 3, the versions passing all design gates ranked by bootstrap p05 of mean R. The count of versions tried (18) is reported beside every finalist. If none passes, no finalist is named and the validation rows are never read.
`finalists.json` is written and its sha256 recorded in `looks.json` BEFORE `validate.py` can read a validation row (the script refuses without it). One validation look per finalist.
**Validation (all):** trades >= 30 and event days >= 20; mean R > 0; positive at 2x costs; profit factor >= 1.1; positive without its best 5% of symbols; mean R above the 95th percentile of the in-regime control (a) and control (b)
(stricter: both); positive in at least half of the validation months with 3 or more trades. Bootstrap p05 is reported, not required (as the lead's rule).
**Paper route:** a finalist that passes both goes to paper as an unpassed forward test at 0.25% risk a trade, stopped at -5R total or after 30 trades averaging below 0R, promoted at 30+ trades averaging +0.15R or better.
Targets reported, never forced: win rate above 60%, planned R:R >= 2, mean net >= 3% a trade. "Nothing passes" is a valid result.

## Hard limits
Write only in `scripts/research/round14/w4_closing/` (bulk files in `work/`, git-ignored). No change to src/, strategies/, config/, vault/, tests/, ui/, data/portfolio/. No state-changing git, no servers, no agent runs, no live scan. Free public data only.
