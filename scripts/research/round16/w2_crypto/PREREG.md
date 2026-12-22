# Round 16 W2 (crypto) pre-registration — written 2026-12-22 before any Part B result

Binding: `scripts/research/round16/BRIEF.md` and round 15 BRIEF sections "Data on disk", "Splits", "Costs", "Method",
"Pass rule for the paper route", "Already failed". Ledger rows checked: Table A (A01-A78), rounds 11-15 rows, LIT-1..3.
Budget: at most 40 versions, at most 3 finalists. Every version below is counted, listed and reported, pass or fail.

## Splits
- F1, F4 (1m bars): design = bars before 2023-01-01 (BTC/ETH from 2020-01, SOL from its 2020-09 perp listing);
  validation = 2023-01-01 .. 2026-12-10, whole and per year 2023/2024/2025/2026. Validation years were read by earlier
  rounds for other rules (Table C); there is no clean holdout; the paper forward test is the held-back test.
- F2 (options, round 14 engine M trade lists): design 2021-04-02 .. 2022-12-31, validation 2023-01-01 .. 2026-12-04
  (the same split round 14 used; V36 was chosen on that design and read on that validation, so F2's validation is
  a second read of the same months for a different filter: stated in the report).
- F3 (book): sizing chosen from each part's design trade list only; scored on 2024-07-01 .. 2026-10-31 (the round 15
  book window; read before, Table C), at 1x and 2x.
- Regime-first: every version is scored inside the round 14 shared label (bull / mixed / bear,
  `round14/regimes_crypto.csv`, the label of the day before) and the fast-bear flag (BTC 30-day return < -15%, day
  before), design and validation. A gate may be chosen only from design cells and is reported both ways.

## Costs (fixed)
Perp taker 0.05% a side, slippage majors (BTC, ETH, SOL) 2 bps a side, real funding at every 8h stamp crossed
(shared `binance_vision/funding` + `round13_crypto/funding`); results at 1x and 2x (fees and slippage doubled, funding
not). Entry at the next 1m bar's open after the decision bar closes (1 bar latency). Options: round 14 engine M costs
(measured half-spreads, Deribit fee min(3 bp of index, 12.5% of premium)); 2x = round 14 `x2` variant where present.

## F1. Trend-day capture with volatility-scaled noise bands (Zarattini, Aziz, Barbon 2024, SFI RP 24-97)
- Failed parent: A07 (15m-4h breakouts and momentum, -0.01 to -0.13R; cause F4: costs 0.2-0.4R a trade against 1-2%
  stops, and fixed-lookback triggers fire on ordinary noise); also R15-3 (OI-confirmed 6h break, gross +0.091R below
  costs). Route: the trigger is the time-of-day noise boundary, so it fires only when the move from the session anchor
  is larger than the average move at that minute over the prior 14 days; the exit trails with max(band, VWAP) and
  otherwise holds to the session end, so trend days pay many round trips and ordinary days exit near the band.
- Rule verified against the paper text (2026-12-22, alexandria.unisg.ch PDF): move(d, m) = |close(d, m) / open(d,
  anchor) - 1|; sigma(m) = mean of move over the previous 14 sessions at the same minute-from-anchor; UB = max(open,
  prev close) x (1 + sigma), LB = min(open, prev close) x (1 - sigma); decisions at HH:00/HH:30; long if close > UB,
  short if close < LB; trailing stop long = max(UB, VWAP), short = min(LB, VWAP), checked at decision marks; flat at
  the session close; a cross to the opposite band reverses. Size = min(4, 2% / 14-day daily vol).
- Crypto adaptation: UTC session 00:00-24:00, anchor = 00:00 open; prev close = the 00:00 open (24/7, no gap), so
  UB = open x (1 + sigma). VWAP from the anchor, 1m typical price x quote volume. Hard protective stop placed at entry
  at the anchor open (long stop = open, short stop = open), checked on every 1m bar: this is the R unit
  (S = |entry / open - 1|). R = net / S. Flat at the first 1m open at or after the session end (time exit).
  Reversal: a cross to the opposite band at a mark closes the trade (its own row) and opens the other side at the same
  next open. The first mark of a session is anchor + one decision interval; no entry in the last 60 minutes.
- Coins: BINANCE BTCUSDT, ETHUSDT, SOLUSDT perps (1m). One position per coin per version.
- Round 1 versions (design):
  - V01 30m marks, exit max(band, VWAP) at marks, market entry (the paper, adapted).
  - V02 15m marks, else V01.  V03 10m marks, else V01.
  - V04 1m marks (every minute: the 1-minute ask), else V01.
  - V05 30m marks, trailing exit checked on every 1m close instead of at marks.
  - V06 30m marks, exit at the band only (paper's base model, no VWAP).
  - V07 30m marks, stop entry: from each mark a resting buy stop at UB(next mark's sigma not used: the UB at the
    mark) / sell stop at LB, valid until the next mark; fills on touch plus slippage.
  - V08 US anchor: session 13:30-20:00 UTC, anchor = 13:30 open, prev close = 20:00 open of the previous day,
    UB = max(open, prev close) x (1 + sigma), 30m marks, else V01.
  - V09 30m marks, fixed exits: hard stop at anchor, target 2R, flat at session end (no trailing).
  - V10 30m marks, cost gate: enter only when sigma at the mark >= 3 x the round-trip cost (0.14%).
  - V11 30m marks, sigma lookback 90 sessions (paper Q6: longer windows best), else V01.
  - V12 30m marks, long side only and short side only reported as cells of V01 (not new versions); V12 = V01 on
    15m marks with the 1m-close trailing exit (V02 + V05 combined).
- Round 2 (design only, at most 4 versions, counted): take the round 1 version with the best design mean R among those
  with >= 100 design trades; try (a) the regime gate chosen from its design cells (bull/mixed/bear x fast), (b) its
  side cell restriction if one side's design mean < 0, (c) its best partner from {V10 cost gate, V11 lookback} if that
  partner beat V01 on design, (d) a break-even move once +1R is reached. Finalists from F1: at most 2, chosen on design.

## F2. A payoff with no direction call: condors only when implied vol is rich against the forecast band
- Parent: round 14 W3 always-sell condors (all 18 lost in validation) and its IV - RV > 5 filter (negative); V36's
  filter is DVOL >= its own 365-day median. Cause: premium is rich only some of the time and a trailing realised vol
  is a poor estimate of the next week's. Route: compare DVOL with a FORECAST of the next 7 days' realised vol, the
  app's proven object (range bands hold 72-79%): a HAR-style log-vol model (daily, weekly, monthly realised vol from
  Deribit BTC/ETH perp hourly bars, round 14 cache) fitted on design only; ratio = DVOL / (100 x forecast annualised
  vol). Enter when the ratio is at or above a design percentile.
- Trades: round 14 engine M `m_trades.csv.gz` `base` rows (entered every day at 08:00 UTC, priced by the reconciled
  model). Daily decision, one position per coin at a time (next entry after the previous expiry).
  - V21 IC 0.30/0.10 7d hold, ratio >= design median.  V22 same, ratio >= design 67th percentile.
  - V23 IC 0.20/0.05 7d hold, ratio >= design median.
  - V24 IC 0.30/0.10 7d hold, Fridays only, ratio >= design median (direct challenger of V36's DVOL-median filter).
  - V25 V24 AND V36's F2 filter (DVOL >= its 365-day median).
  - V26 IC 0.30/0.10 28d hold, ratio >= design median.
- Data limits (stated now): no 1-day option engine exists (prints only from 2024-11), so daily-expiry structures are
  not tested; engine M prices from DVOL x k, k from 2024-11..2026-12 prints (round 14's calibration, a known leak it
  reported); 2x cost = round 14's `x2` variant rows (available on daily `base` entries? if not, 2x = R minus the
  entry half-spread and fee again, stated in DEVIATIONS before reading).
- R = pnl / max loss (defined risk). Controls: (a) random entry days, same coin, same count, one at a time; (b) the
  signal days shifted by a random 1-7 days.

## F3. The book, not the rule (Crypto Forced-Flow Book: LDS 1%, DNS 0.25%, V36 0.25%, 5% open-risk cap)
- Cause addressed: F1/F5 (one rule's regime and fade) by combining uncorrelated forced-flow payoffs; levers are
  sizing and regime exposure, never a new entry. Choices from each part's design trade list only.
  - V31 per-part risk = quarter Kelly of the part's design R (mean/var), clipped to [0.25%, 1%].
  - V32 equal risk contribution: risk proportional to 1 / design stdev of R, scaled so the book's average risk equals
    the current book's, clipped to [0.25%, 1%].
  - V33 regime exposure: a part is switched off in a (shared label) regime where its design mean R < 0 with >= 10
    design trades there; otherwise current sizes.
- Scored on 2024-07-01..2026-10-31 at 1x and 2x with the round 15 book code (cap 5%, weekly block bootstrap 5,000).
  DNS design = 2022 only (14 trades): its size stays 0.25% in V31/V32 when the design sample is under 30 trades.

## F4. Own route: forecast-band breach (vol surprise) on 15m decisions
- Parents: A07 (breakouts), A09 (range reversion), A38 (the range forecast: holds, not a trade). Cause of A07/A09:
  thresholds not scaled to the current volatility state, so most triggers are noise (F4). Route: the threshold is a
  calibrated forecast quantile: at each 15m close, the 90% (10%) quantile of the move since the last hourly close
  implied by a Laplace log-scale model on 1h volatility features (mean |1h log return| over 1, 6, 24, 168 hours and
  hour-of-day), fitted on design only (`crypto_hourly_study.fit_scale` objective). A close beyond the 4h band =
  a 10% tail event by construction.
  - V41 continuation: market entry, stop at the band centre (last hourly close), target 2R, time exit 4h.
  - V42 continuation, exit at 4h only (stop at centre).
  - V43 fade: enter against the breach, stop = the breach close + the band half-width, target = centre, 4h exit.
  - V44 continuation, limit entry back at the band edge (fill-through rule), valid 1h, else V41.
  - Round 2 (design only, at most 2): regime gate from design cells; side restriction.
- Coins BTC, ETH, SOL perps 1m (15m decisions from closed 1m bars).

## Scoring and pass rule
Exactly round 15's paper-route pass rule (design: >= 30 trades or >= 20 event days, mean R > 0 with day-clustered
bootstrap 5th pct > 0, PF >= 1.2, positive at 2x, beats both controls; validation: >= 30 trades, mean R > 0, positive
at 2x, PF >= 1.1, positive without best 3 coins (for 3-coin rules: without the best coin, stated) and best 10 days,
beats the in-regime random control, positive in >= 3 of 4 validation years). Grade-B gates of `config/risk.yaml
-> backtest_gates` reported beside it. Monte Carlo 5,000 day-clustered draws; demo account 100,000 USDT at 0.25% and
1% risk, 1x and 2x. No lookahead: one F1 and one F4 signal re-computed on data truncated at the signal bar.
Simulator proof: F1/F4 use the round 15 W1 walker conventions (reconciled to the official engine via round 13);
F1's trailing walker is checked against the W1 walker on fixed-exit V09 trades (same entries, same exits).
