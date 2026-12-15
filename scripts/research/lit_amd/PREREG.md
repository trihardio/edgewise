# LIT AMD research: preregistration (written 2026-12-13, before any backtest result)

Asked by Rassam (2026-12-13): understand the "LIT AMD" strategy in the TikTok video by restnnn ("HOW I CAUGHT THESE HIGH
RR TRADES ON CPI USING LIT (FREE BREAKDOWN)", uploaded 2026-12-10, 15:37), implement it, improve its confluences,
backtest it on NQ, crypto and forex, and tune it for crypto majors, alts and memecoins. Rassam went to sleep after the
ask: every choice below is the recommended one and is logged in the Decision Log.

## What the video says (local WhisperX transcript + 14 frames; quotes are the transcript's words)
- Charts: NQ1! 5m and 1m (also ES1!, GC1!, CL1! 5m), 15-second for refinement. Labels "Inducement" sit on small swing
  highs/lows inside ranges and wedges; purple boxes are higher-timeframe POIs.
- Inducement: "a high in the middle of the range from this distribution leg". After a distribution leg, "price is going
  to soon come back up ... re-accumulate ... and get that re-sweep. This is going to be an inducement that you want to
  take a trade off of". "Inducement leads to another inducement" / "this sweep leads to another sweep".
- Key levels for the entry: "an open, a lower time frame order block, like a one-minute order block ... or off of a
  B&R level", the daily open ("you can see where the daily open is sitting"), MSNR levels, 15m/11m order blocks, an
  hourly fair value gap, OTE.
- Entries: "limit a sweep" (a resting limit at the swept level), "an F-boss entry" (a break of structure after the sweep),
  continuations with ~20 point NQ stops, exhaustion candles ("inducement plus exhaustion").
- Stop: "your stop loss will have to go at this high no matter what" (the protected high), 20-40 NQ points.
- Target: the "draw on liquidity", e.g. the low of the leg or an older low (moves of 170, 400, 500 NQ points shown).
- SMT with ES: "divs is going to hold accumulation no matter what"; the diverging high is the protected one.
- News: FOMC (9 Dec 2026) and CPI (10 Dec 2026) made the moves; "this was going to be like a CPI type of trade".
- Sessions: accumulation through Asia and London, manipulation and distribution in New York (09:30).

## Codified rule (the literal reading; "short" shown, "long" is the exact mirror on inverted prices)
Structure bars S, entry bars E (closed bars only; S bars are E bars resampled, label = bar start, used after they close).
Swing pivots on S with 2 bars each side, known only 2 bars after the pivot. ATR = 14-bar mean true range on S.
1. **Distribution leg:** an S bar closes below the last confirmed swing low (bearish BOS). Protected high H = the highest
   high from that swing low's bar to the BOS bar. Displacement: H - BOS close >= 1.5 ATR. The leg stays live for 48 S
   bars, until any S high >= H, or until a gap of more than 30 minutes in the bars (NQ's 17:00 New York break, which is
   also where the continuous contract rolls; FX and crypto only at the weekend).
2. **Inducement:** a swing high confirmed after the BOS bar, below H, whose position in the leg range
   (I - LL) / (H - LL) is between 0.25 and 0.75 ("in the middle of the range"); LL = lowest low from the BOS bar to the
   confirmation bar. Each confirmed swing high that qualifies is one inducement event.
3. **Sweep:** the first E bar after the confirmation with high > I + 1 tick and high < H.
4. **Entries (three, each a version):**
   - E1 limit: sell limit at I resting from the confirmation; fills only if a bar trades through I by a tick. Stop H + buf.
   - E2 F-BOS: after the sweep bar, the first E bar within 30 bars that closes below the sweep bar's low, while H holds;
     market entry at the next bar's open. Stop = highest high since the sweep + buf.
   - E3 exhaustion: an E bar within 30 bars of the sweep that trades above I, stays below H, closes back below I and has
     an upper wick >= 50% of its range; market entry at the next open. Stop = that bar's high + buf.
   - buf = max(1 tick, 0.05 ATR at the confirmation). Target = LL (the draw on liquidity). A trade whose planned reward
     to risk (from the decision price) is below 1.0 is skipped.
5. **Exit:** stop, target, or a time exit 8 hours after entry; never held across a >30 minute gap in the bars. The
   stop counts when one bar touches both. One trade at a time per instrument.
6. **Windows (each a version):** W_all = any hour; W_ny = sweep or limit fill between 08:30 and 11:00 New York time.

## Markets, bars, splits (design / validation)
| Group | Instruments | S / E | Design | Validation |
|---|---|---|---|---|
| NQ | CME Nasdaq-100 futures, continuous front month (LSE Data `futures/NASDAQ100`) | 5m / 1m | 2017-01-01..2022-12-31 | 2023-01-01..2026-12-11 |
| FX | EURUSD, GBPUSD, USDJPY, AUDUSD (LSE Data `forex`) | 5m / 1m | 2017..2022 | 2023..2026-12-11 |
| Crypto majors | BTCUSDT, ETHUSDT Binance perps | 5m / 1m | 2020-01..2022 | 2023..2026-12-10 |
| Crypto alts | point-in-time top-100 Binance perps by month, minus BTC, ETH, stablecoins, memecoins | 1h / 15m | 2020-10..2022 | 2023..2026-10-31 |
| Memecoins | the same top-100 months, coins in CoinGecko's `meme-token` category (ticker matched; same-ticker non-meme projects excluded: BTC, LUNA, MASK, BLZ, JOE, RONIN, SC, GHST, AI, BABY, AVA, PUMP) | 1h / 15m | 2020-10..2022 | 2023..2026-10-31 |
A trade belongs to the split of its signal time. A coin trades in a month only if it is in that month's top-100 list.
The validation years were read by earlier rounds for OTHER rules (crypto) and never for this one; there is no clean
holdout: the paper forward test is the held-back test.

## Costs (per fill; every result also at 2x)
- NQ: 1 tick slippage (0.25 pt) + $2.25 commission and fees a side ($20 a point). PLACEHOLDER broker figure.
- FX: `config/markets.yaml` forex.slippage_bps.majors = 1 bp a fill (the house spread stand-in; no swap: 8h max hold).
- Crypto: taker 0.05% + slippage 2 bps (majors), 10 bps (alts), 100 bps (memecoins) a side (`config/markets.yaml`).
  Funding is not charged (8-hour cap, at most one stamp; reported as a limit).

## Rounds and version budget (max 16 versions a group, 80 in all; every one listed in the report)
- **Round 1 (design only):** E1/E2/E3 x W_all/W_ny = 6 versions a group. Pick = highest design mean R at 1x costs
  among versions with >= 100 design trades (fewer: the most trades).
- **Round 2 (design only), one lever at a time on the round 1 pick** (levers that need the sweep to have happened, SMT
  and exhaustion, go on the best of E2/E3 when the pick is E1):
  L1 SMT (NQ vs ES, EURUSD vs GBPUSD and back, BTC vs ETH and back; the partner fails to exceed its own high of the
  inducement's pivot bar between that bar and the decision bar) ·
  L2 POI (an unfilled bearish S fair value gap from the leg, or the daily open (18:00 New York for NQ, 17:00 for FX,
  00:00 UTC for crypto), lies between I and H; E2/E3 also need the sweep to reach it) ·
  L3 news day (CPI, NFP or FOMC day, New York date) · L4 the other window (W_ny if the pick is W_all; London 02:00-05:00
  plus W_ny if the pick is W_ny) · L5 reward to risk >= 2 (the house minimum) · L6 break-even at +1R ·
  L7 costs <= 10% of the planned risk · L8 trend agree (prior daily close vs its 50-day mean; crypto alts and memes
  use BTC's shared regime label from `scripts/research/round14/regimes_crypto.csv`: bull = longs only, bear = shorts only)
  · L9 slower structure (crypto only: majors S=15m with E=1m; alts and memes S=4h with E=15m).
  A lever is kept if it raises design mean R by >= 0.03R and keeps >= 100 design trades. Stack = all kept levers.
- **Finalists (max 2 a group):** the stack and the best single lever, if their design mean R >= +0.10R at 1x and > 0
  at 2x costs. A group with none gets no validation read and is reported as failed on design.
- **Round 3:** one validation read per finalist; year by year; Monte Carlo (day-clustered bootstrap, 5,000 draws);
  demo account (100,000, 0.25% and 1% risk); controls; regime split (shared label for crypto, SMA200 for NQ/FX).

## Controls
(a) Random entries: each trade re-drawn 20 times on another day of the same split, same instrument, same side, same
New York hour, entry at a random minute of that hour, same stop distance in ATR units, same reward to risk, same exits.
(b) Shifted: the finalist's signals moved by a random 1-7 days (same time of day), same stop distance in ATR units and
reward to risk.

## Pass rule (D-188 paper route, the round 15 wording; never looser)
- Design: >= 30 trades; mean R > 0 with the day-clustered bootstrap 5th percentile > 0; profit factor >= 1.2; positive
  at 2x costs; beats both controls.
- Validation: >= 30 trades; mean R > 0; positive at 2x costs; profit factor >= 1.1; positive without its best 3
  instruments (single-instrument groups: without its best 10 days) and without its best 10 days; beats the random
  control; positive in at least 3 of the 4 validation years it traded in (2026 counts with 10+ trades).
- A passing rule goes to paper unpassed at 0.25% risk (`config/risk.yaml → paper_route`). The full `backtest_gates`
  (100 trades, PF 1.3, DD 25%, +0.15R, OOS/IS 0.5) are reported beside it and claimed only when met.
- Reported, never forced: win rate with the break-even win rate beside it, trades a year, planned reward to risk.

## Causality proof
For a sample of signals in every group: cut the bars at the signal's decision bar, recompute, and require the same
signal (same levels). The simulator's self-test and a reconciliation against `src/edgewise/backtest/` on shared trades
come before any result is trusted. An Opus reviewer subagent reads `rules.py` for lookahead before the validation read.
