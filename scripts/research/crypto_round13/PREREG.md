# Crypto round 13 (W4, crypto intraday): pre-registration

Written 2026-12-11 07:20 UTC, before any bar of any test window below was read for a result. Owner: workstream W4.
Rules of the round: `scripts/research/idx_round13/BRIEF_COMMON.md`. Code: `scripts/research/crypto_round13/`.
Results: `data/results/research/crypto_round13/`. Downloads: `data/cache/round13_crypto/`.

Read before writing this file (so these are not fresh for me): the crypto research ledger (Tables A, C, D, Lists E, F,
round 11 and 12 rows), the round 10 web-search section, the memory notes named in the brief, the round 10/11 harness
code, the D-152 strategy YAML. No bar of BTC or ETH at 1-minute resolution has been read by me, and no event table.

## Novelty (from the ledger; details in report.md)
- Hour-of-day, first hours of the UTC day, weekday and weekend effects: A14 (lab, top-40 alts, about 0.1% or less over
  1-4 h); round 10 web search (22:00-24:00 UTC BTC effect fails a 2017-26 re-run); round 11 web search (nothing on
  weekday or session effects). DROPPED as a generic family. A specific, mechanism-led session rule is kept (M3).
- CME weekend gap fill: round 10 web search only ("not found with credible 2022-26 evidence"); never backtested here. KEPT (M2).
- Funding-stamp returns: round 10 web search only; round 11 read a funding study (1h continuation +11.4 bps, below
  alt costs); funding extremes on 1h-1d and weekly horizons failed (A33, A44). Never tested at the stamp minute on
  majors. KEPT (M4), cheap because it shares M1's data.
- Options expiry (Deribit Fri 08:00 UTC): no free strike open-interest history (Table D2: Deribit skew no free
  history); without it the rule is a weekday-hour effect, already covered. DROPPED.
- Macro release reaction (CPI, NFP, FOMC): not in any table. KEPT (M1).
- Intraday time-series momentum: A14 measured the UTC-day version on alts (correlation -0.03 to -0.06). The US-session
  version tied to the spot-ETF fixing hour is new. KEPT (M3).
- Order flow (aggTrades, bookDepth): never used (Table D2) but the published effects live at seconds to minutes and
  1-2 bps (15-minute reversal 1.3 bps vs 5 bps, A65); BTCUSDT aggTrades alone run to tens of GB. DROPPED, no download.
- Listing Decay Short intraday entries: round 10 tested a lower sell-stop entry (LDS-G1) and a 3-day-high exit; round
  11 tested filters and exits. A higher (bounce) sell-limit entry was never run. KEPT (M5), paired against the parent.
- Coinbase / Upbit premium intraday: Coinbase candles probed in round 11 (scout f), not tested; round 11 web search
  found nothing credible. Arbitrage closes venue gaps in seconds, so an hourly premium is mostly the USDT/USD rate and US
  demand, which M3 already proxies. DROPPED for this round (named in report as not tested).

## Families (each: who is forced or slow, and why the move could outlive costs)
- **M1 Macro release reaction, BTC and ETH perps.** Leveraged perp traders are liquidated in the first minutes after a
  US CPI, NFP or FOMC surprise (forced), and US institutional money re-prices over the next hours (slow); either the
  overshoot reverts or the slow money extends the move, and a 1-4 h move after a release is several times the 0.14%
  majors round trip.
- **M2 CME weekend gap, BTC (and ETH from the CME ETH launch 2021-02-08).** CME futures desks and, since 2024, spot-ETF
  authorised participants cannot trade between Friday 16:00 and Sunday 17:00 Chicago time, so the weekend price is set
  by thin offshore flow; when the regulated venues reopen, that flow re-prices it (fade or follow), and weekend gaps of
  1-2% are 7-14 times the round trip.
- **M3 US-session momentum into the spot-ETF fixing hour, BTC and ETH.** Spot ETFs (BTC from 2024-01-11, ETH from
  2024-07-23) strike NAV on the 15:00-16:00 New York reference-rate window, and issuers buy or sell the day's net
  creations around it (forced, time-bound), while the day's creations follow the day's US demand; so the US-session
  move should continue into the fixing hour, an effect absent before 2024 (the design years are its placebo).
- **M4 Funding-stamp flow, BTC and ETH.** Holders of the paying side close just before a large funding stamp (00, 08,
  16 UTC) to skip the payment and re-open after it (forced by the clock); the size scales with the funding rate, and
  at |rate| >= 0.03% per 8 h the payment and the flow are of the order of the 0.14% round trip.
- **M5 Listing Decay Short, bounce entry.** New listings carry airdrop and unlock supply that sellers distribute into
  intraday bounces (slow, persistent supply), so a sell limit a few percent above the signal close should fill on
  most signals and, with the parent's stop and target prices unchanged, buy a larger reward:risk.

## Data (all free, no key)
- D1 Binance USDT-M perp 1-minute klines, BTCUSDT and ETHUSDT, data.binance.vision monthly zips 2020-01..2026-11 and
  daily zips 2026-12-01..latest; REST fapi/v1/klines only for a day the archive lacks. About 1.9 MB a month a symbol:
  about 0.32 GB downloaded, well under the 5 GB cap. Stored as parquet in `data/cache/round13_crypto/perp_1m/`.
- D2 Funding: existing `data/cache/binance_vision/funding/` (read-only, 2020-01-01..2026-11-27) plus REST
  fapi/v1/fundingRate from 2026-11-27 on, stored in my cache.
- D3 Event times. CPI and NFP release dates from ALFRED vintages (St. Louis Fed, free, no key: the first vintage that
  holds the reference month), fetched into my cache; BLS answers scripts with HTTP 403 (checked 2026-12-11), so it is
  not used. Release minute 08:30 America/New_York. FOMC scheduled statement days from federalreserve.gov calendar
  pages, statement minute 14:00 America/New_York; unscheduled meetings (2020-03-03, 2020-03-15) excluded. Dates are
  checked by a timing test that reads only volume: the 1m quote volume in the release minute against the same minute
  on non-event weekdays (ratio > 2 expected); no return is read for this check.
- D4 NYSE trading days: union of the cached SPY daily bars (read-only); early-close days (day after Thanksgiving,
  Dec 24, Jul 3) excluded from M3.
- D5 For M5: existing perp 1h, spot 1d (first-bar date = listing day), funding caches (read-only) plus November 2026
  and December 2026 1h perp bars and funding for coins whose spot listing is on or after 2026-07-01, into my cache.
- Bar sanity before any test (by year: flat bars, zero volume, zero or missing prices, missing minutes, duplicate
  stamps, payload checks on every REST answer).

## Windows (entry times, UTC)
- Design: 2020-01-01..2023-12-31. Validation: 2024-01-01..2025-03-31. Holdout: 2025-04-01..2026-11-27.
- Forward sample: 2026-11-28 to the last closed bar downloaded (expected 2026-12-10). Reported apart, never as proof.
- M2 ETH events only from 2021-02-08 (CME ETH futures launch). M3: the design years are a placebo (no spot ETF); M3's
  cell is chosen on validation, the first ETF-era window.
- M5: the parent rule's own windows were read by rounds 7, 8, 10, 11. The paired difference (bounce entry minus
  parent) was never read in any window; the windows above apply to it.

## Common trade rules (M1-M4)
- Instruments BTCUSDT, ETHUSDT perps; trades pooled over both. Signals use only 1m bars closed before the decision
  minute; entry at the open of the decision-minute bar.
- Costs (config/markets.yaml, majors): taker 0.05% a side plus 2 bps slippage on every fill (entry, stop, target, time
  exit). A stop fills at the stop, or the bar open if the bar opened past it. Actual funding at every settlement the
  position is open across (rate > 0: long pays, short receives). 2x costs = fees and slippage doubled, funding as is.
- Risk unit S (a distance in %): M1, M3, M4: 1.5 x ATR(24) of 1h bars closed before the decision (ATR as % of the last
  close). M2: half the gap. Planned target 2S (planned reward:risk 2). Stop and target checked on 1m bars, stop first
  when one bar touches both. Then a time exit at the cell's hold. R = net return / S.
- No position overlap per symbol inside a family (a new event while one is open on that symbol is skipped).

## Cells (frozen; pooled BTC + ETH)
- M1 (8): reaction window k in {5, 15} min (move from the close of the minute before the release to the close of
  minute k-1 after it; entry at minute k) x direction {follow, fade} x hold {60, 240} min. m = 0 skipped.
- M2 (8): |gap| >= {1%, 2%} x {fade (target = Friday close level), follow} x hold {24 h, 48 h} from the reopen.
  Gap = close of the minute before the reopen / close of the minute before the Friday close - 1. Friday close
  16:00 America/Chicago (Thursday when Friday is Good Friday or Dec 25 / Jan 1); reopen Sunday 17:00 America/Chicago
  (Monday when Monday is Dec 25 / Jan 1).
- M3 (4), follow only: A sig 09:30-15:00 ET, trade 15:00-16:00 ET; B sig 09:30-15:30, trade 15:30-16:00; C sig
  09:30-10:00 (first half hour), trade 15:30-16:00; D = A only when |sig| >= 1%.
- M4 (6): |last settled funding| >= {0.03%, 0.05%} per 8 h x leg {pre: from T-60m to T-1m, against the paying side
  (short when rate > 0); post: from T+1m to T+60m, with the paying side (long when rate > 0); through: from T-60m to
  T+60m on the receiving side}.
- M5 (2): V1 sell limit at signal close x 1.02, V2 at x 1.04, valid during the 24 hourly bars of the next UTC day; fill
  when a 1h high trades through the limit by 0.1% (a conservative stand-in for one tick); fill at the limit (no
  slippage, taker fee charged anyway), or the bar open if it opened above. Stop price and target price = the parent's
  (parent: market at next daily open, stop = entry + max(5-day high - close, 5% of close), target 2R, half off at 1R,
  stop to break-even after 1R, 60-day time stop). No trade if the limit is at or past the stop. Partial and
  break-even at the variant's own 1R. Not filled = 0 R. Execution on 1h bars, real funding, alt costs (0.05% + 10 bps).
  The parent is re-simulated on the same 1h bars and reconciled against round 11's engine trades first (gap reported).

## Selection (design and validation are read for every cell; the holdout is not)
- M1, M2, M4: finalist = the cell with the highest validation day-clustered t among cells with design mean R > 0,
  validation mean R > 0 at 1x and at 2x costs, and validation t >= 1.5. None qualifies: the family stops, no look.
- M3: same, without the design condition; the validation mean R must also exceed the design (placebo) mean R.
- M5: finalist = the variant with the higher validation mean paired difference (variant minus parent, per signal,
  unfilled = 0) among variants with design and validation paired difference > 0 and the variant's validation mean R a
  fill > 0 at 2x costs.
- At most 3 finalists in all, ranked by validation t if more qualify; named in `looks.json` before the look. ONE
  holdout look each. No change after a look.

## Holdout pass rule (all must hold; stricter than the brief's, never looser)
1. Mean R > 0 and the day-clustered bootstrap (10,000 draws) 5th percentile of the mean > 0.
2. Day-clustered t >= 2.5.
3. Profit factor >= 1.3.
4. >= 100 holdout trades (fewer = fail of this item, reported with the reason).
5. Mean R > 0 at 2x costs.
6. Positive without the best 10 days; M5 also without its best 3 coins; M1-M4 positive on BTC alone and on ETH alone
   (two coins: this replaces "without the best 3 coins").
7. Positive in at least 2 of the calendar years 2024, 2025, 2026 (validation plus holdout trades), and the holdout
   stays positive with its best calendar year removed.
8. Beats both controls at p < 0.05 (finalist holdout mean R above the 95th percentile of 1,000 control draws):
   M1: (a) random minutes of the same symbol in the holdout, same rule, same count; (b) the same clock minute shifted
   to non-event weekdays (+-1 to 4 weeks). M2: (a) pseudo-gaps over random 49-hour spans starting at a random minute;
   (b) the same rule on Tuesday 16:00 to Thursday 17:00 Chicago pseudo-gaps. M3: (a) block-shuffled signals (another
   day's signal sign on this day's trade hour); (b) the rule shifted 6 hours later (no fixing window). M4: (a) the same
   legs at the non-stamp hours 04, 12, 20 UTC with the same funding condition; (b) random hours. M5: (a) the same limit
   rule on random young-coin days (age 10-24, any day, not only down days) of the holdout; (b) the paired parent.
9. M5 only: the paired difference is > 0 with its day-clustered bootstrap 5th percentile > 0, and the variant passes
   items 1-8 on its fills.
- Reported for every finalist, pass or fail: trades, trades a month, independent event days, win rate and break-even
  win rate, mean R, mean net % a trade, planned reward:risk, profit factor, max drawdown of a demo account at 1% risk a
  trade (equity booked at exits), by-year table, result without best 10 days (and best 3 coins), result at 2x costs.
  Under about 4 trades a month = "too rare to forward test" even if it passes.

## Looks budget
At most 3 holdout looks this round. Logged in `data/results/research/crypto_round13/looks.json` (frozen cell, file
hash, time) before the look; the code refuses a holdout row without that entry.

## Deviations
(none yet; any later change is logged here with the time and the reason)

### Deviation 1 (2026-12-11, about 07:30 UTC, before any M1 result was computed): event-date sources
- The St. Louis Fed (ALFRED and FRED) stopped answering this client after about 314 requests (connection refused or timed out
  on four later checks). Round 9's `cpi_release_dates.csv` came from the same ALFRED method; my own
  bisection reproduced it exactly for all 41 months it finished (2019-12 onward), so CPI dates are taken from that file
  (read-only), ref months 2019-12..2026-10. The November 2026 CPI (forward window) has no date source and is left out.
- NFP: no open source answered (BLS refuses scripts; a Wayback copy of BLS was refused by the session's permission
  check and not used). NFP dates are placed by the BLS publication convention (the Friday 20 or 27 days after the
  Saturday ending the week that holds the 12th) and confirmed by volume only: of the two Fridays (CPI days excluded),
  the one whose 08:30 New York minute has the larger BTC perp quote volume against the median of the same minute on
  non-event weekdays within +-30 days, kept only if that ratio is >= 3. Months the convention cannot place (for example
  the 2025 shutdown months, or a Thursday release before July 4) are dropped. Every NFP date is listed in events.csv
  so a person can check it against BLS. No return is read for this step.
- M5 paired difference: computed on the signals the parent actually took (one position per coin), with the variant's
  order simulated for each of them; the variant's own stand-alone run (one order or position per coin) gives its
  fill statistics. This choice was in the code before the M5 run but was written into this file only after the run
  (an honest note: the M5 design/validation numbers were already printed when this line was added).

### Deviation 2 (written after the single holdout look; the code it describes was in families.py before any run)
- M2 exchange closures: besides the literal "Dec 25 / Jan 1" in the M2 section, families.py also treats the observed
  CME holidays as closed: Friday 2021-12-24 (Christmas observed), Monday 2022-12-26 and Monday 2023-01-02 (observed),
  so the gap is measured from the last real Friday close or to the real reopen. This was set in families.py at
  07:22 UTC, before run.py was first started; it is logged here because the prereg wording was narrower.
- Engine reconciliation for the majors walker (lib.walk): no live majors intraday strategy exists, so the check ran on
  a purpose-written 1h breakout spec (`specs/reconcile-btc-1h.yaml`, BTCUSDT perp, 2024, funding off in both; the
  engine needs a non-zero perp funding, so 1e-12 was passed). 423 trades, largest gap 2e-12 R, exit reasons identical.
  M5 was reconciled against the round 11 engine trades of the live Listing Decay Short, as planned.
- M1 NFP dates were chosen with a volume test (Deviation 1); that makes NFP days lean toward busy days. M1 failed its
  design gate in every cell, so this did not change any decision.
