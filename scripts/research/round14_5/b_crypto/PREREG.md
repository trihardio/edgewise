# Round 14.5 B crypto: faster bear label, the live book by label, gated rules. Pre-registration

Written 2026-12-12 (UTC) before any result of this workstream existed. Folder: `scripts/research/round14_5/b_crypto/`
(the only place this workstream writes). Rules above this file: `../BRIEF.md`, `../../round14/BRIEF_COMMON.md`,
`../../idx_round13/BRIEF_COMMON.md` (tooling quirks, method items 1-8 and 10).

Read before writing this file: the three briefs, round 14 W2 (`report.md`, `PREREG.md`, `common.py`, `t2_existing.py`,
`sim.py`, `fam.py` structure), the round 10 limit-plan walk code (`crypto_round10/limit_plans/lib.py`, `walk.py`), the
D-157 generator (`crypto_round7/limits_hist/gen.py`), `crypto_pit_data.py`, `src/edgewise/data/regime.py`, the DSL doc
(regime, btc), `forwardtest/bot.py` sizing, `config/screener.yaml` forward_bot block, the LDS YAML, and the shape and
counts (by setup, by day) of `data/portfolio/paper.json`. No label, lag or book number of this workstream was computed.

## Data (task 1)
Latest closed bars at writing: daily 2026-12-11, 1h 2026-12-12 18:00 UTC. Public Binance REST, no key:
`api.binance.com/api/v3/klines` (spot 1d, 1h), `fapi.binance.com/fapi/v1/fundingRate`, `fapi/v1/klines` (perp 1h).
Every fetched series is merged onto the shared cache copy in `data/` of this folder (shared cache untouched).
Bar sanity before use: payload must be a JSON list of klines (a dict = refusal, dropped); overlap days with the cache
must match (OHLC within 1e-9 relative); flat bars, zero volume, zero opens counted by year; gaps listed.
Point-in-time top 250 for 2026-12 computed with `crypto_pit_data.pit_members` unchanged (reads November bars).
Swing limit plans for decisions 2026-10-01..2026-12-12 are REGENERATED with D-157's code path (`gen.py`'s functions,
`limits.for_coin`, `engine.run_limit` with the bot's guard = protect exit) on the extended bars; 2x = fees, slippage and
funding doubled (round 10's `scaled`). Check: regenerated plans with decision before 2026-11-27 whose hold/protect exit
closed before 2026-11-27 must equal the stored ones (count, prices, protect R); the gap is reported. Plans before
2026-10-01 come from round 10's stored walks (`prot_r1`, `prot_r2`). Plans still open at the data end are marked at
the last close (stated).
LDS and DNS: round 11 lists (`lds_design`, `lds_holdout`, `dns_trades`) to October 2026; the live stretch
(2026-10-10..2026-12-11) is checked for new signals (new Binance spot listings with a perp aged 10-24 days on a down
day; Binance delisting notices) and any found are simulated with the strategy's own rules on daily bars, real funding.

## Candidate labels (task 2): 8 versions, BTCUSDT spot daily close, label of day t uses closes to t only
Each gives a binary state "fast-bear" (1) or not (0). It gates decisions after t's close (daily plans decided at t+1
00:00 read day t, as W2/`regime.py`).
- L1 `sma50x`: close < SMA50 and SMA20 < SMA50.
- L2 `dd90`: enters on a close <= 0.80 x the highest close of the last 90 days (today included); stays until the first
  close > SMA50 (that day is not bear).
- L3 `ret30`: close / close 30 days earlier - 1 < -0.15.
- L4 `don55`: becomes bear on a close below the lowest close of the prior 55 days; becomes not-bear on a close above the
  highest close of the prior 55 days; starts not-bear.
- L5 `volbear`: close < SMA50 and 20-day realized vol (std of daily log returns) >= its own trailing 365-day median.
- L6 `c200`: close < SMA200 (the shared label without the SMA50 < SMA200 condition).
- L7 `slope50`: close < SMA50 and SMA50 < SMA50 ten days earlier.
- L8 `breadth`: share of the month's point-in-time top 40 coins (>= 50 bars) with close > own SMA50 < 0.30.

## Turning points and lag (descriptive and an eligibility item)
Zigzag on BTC daily closes, 30% reversal, 2017-08-17..latest. Design turning points = dated before 2022-01-01.
Lag at a top = days from the top to the first label-bear day before the next bottom (none: days to the next bottom,
counted as a miss). Lag at a bottom = days from the bottom to the first not-bear day before the next top (0 if not bear
at the bottom). Mean lag = mean over design tops and bottoms. Also reported: share of days bear, BTC return over the
60 days before each bear entry, BTC return while labelled bear, per label, design and validation.

## The live book and its emulation (fixed)
Demo 100,000 USDT, no compounding (risk % of the starting equity), P&L booked on the exit day (open trades marked at
the data end), no portfolio limits (paper orders skip them, D-108), 1x and 2x costs, real funding.
- Swing limit plans (bot, D-133; `limit_offer.swing` 15, smallest size 0.3% = `risk_pct.low`): N = 3 plans a decision
  day (the bot placed about 40 swing limit orders 2026-12-01..12, paper.json), drawn at random from that day's plan
  pool (every PIT top-250 coin, both sides, filled or not; unfilled = 0R). Booked as the expectation: each plan in the
  allowed pool books (3 / allowed pool size) x R x 0.3% on its exit day. When a policy switches one side off, the 3
  slots refill from the allowed side (primary); "no refill" (the switched-off share of slots is simply not traded) is a
  sensitivity line. Protect exit (the bot's guard, round 10 `prot`). The D-182 stale exit is not modelled (stated).
- Intraday limit plans: reference only (off for the bot, D-175); stored round 10 walks, descriptive by label.
- Listing Decay Short: every signal at 1% (FLAT, D-177). Delisting Notice Short: every signal at 0.25% (RISK_CAP).
Windows: design = decisions 2020-01-01..2021-12-31 (plans start 2020-01; LDS 2020-06; DNS none); validation =
2022-01-01..2026-12-11. Per shared-label validation episode (2022-01-14..2023-01-12, 2024-08-10..2024-10-13,
2025-11-16..2026-08-18, 2026-12-04..2026-12-11), per chosen-label bear episode (runs merged across gaps <= 10 days,
kept >= 20 days), and per state (bull / mixed / bear by the shared label; bear / not by the chosen label).

## The one criterion to choose at most one label (design data only)
Policy G1 = "swing limit longs off on label-bear days" (slots refill with that day's shorts).
1. Eligible: mean design turning-point lag shorter than the shared label's.
2. Among eligible labels: the largest design book delta of G1 (% of the demo, 1x costs, decisions 2020-01-01..
   2021-12-31). Chosen only if that delta > 0 at 1x AND at 2x costs. Tie (within 0.1 percentage point): shorter lag.
3. If no label qualifies, none is chosen; the validation table still lists all eight, marked "not chosen, descriptive".
The chosen label is then validated 2022-01-01..2026-12-11 with no change.

## Book policies (task 3): 7 versions, each beside P0 = unchanged
- P1s / P1f: G1 with the shared / chosen label.
- P2s / P2f: W2's switch calls: swing limit long ON only in mixed (0.3%); swing limit short only in bull at half size
  (0.15%; slots refill); LDS 1% in bull, 0.5% in mixed and bear; DNS 0.25% in bull and bear, off in mixed. P2f reads
  bear from the chosen label and bull/mixed from the shared label on its not-bear days. (W2's calls were set with
  validation data: P2s/P2f validation rows are in-sample for those calls; design rows shown too.)
- P3s / P3f: side by state: label-bear = shorts only, not-bear = longs only (3 slots, 0.3%); LDS, DNS unchanged.
- P4f: P3f plus LDS at 1% only on chosen-label bear days, 0.5% otherwise (one sizing variant, LDS is a short).
A policy is an improvement only if validation total % beats P0 at 1x and 2x, max drawdown is not deeper, and the
design delta has the same sign; a policy that saves in bear and costs more in bull/mixed is reported as such.

## New rules gated by the chosen label (task 4): 8 versions, regime-filtered children of failed families
If no label is chosen, these run on L1 (pre-stated fallback) and are marked as such.
- N1 swing limit shorts only on fast-bear days. Parent: bear-only short level-limit plans (round 10 BTC gate swing
  -0.01R / -0.03R; W2 shared bear design -0.476R, validation -0.036R).
- N2 intraday limit shorts only on fast-bear days (reference; intraday is off for the bot). Parent: round 10 BTC gate
  intraday short -0.17R design, -0.09R from 2024-07; W2 shared bear -0.189R / -0.131R.
- N3 W2 F1.1 rally-fade short with fast-bear in place of shared bear. Parent F1 (design -0.429..+0.074R, validation
  -0.037..+0.058R).
- N4 W2 F1.7 bounce fade, fast-bear. Parent F1 as above.
- N5 W2 F4.1 breakdown short (close < prior 20-day low and < SMA50, rank <= 10), fast-bear. Parent F4 (design +0.166..
  +0.450R, validation +0.083..+0.328R; failed bootstrap and without-best).
- N6 W2 F4.3 (55-day low), fast-bear. Parent F4.
- N7 F4.1 only on days fast-bear AND not shared-bear (the lag window). Parent F4.
- N8 F1.1 only on days fast-bear AND not shared-bear. Parent F1.
Mechanics for N3-N8: W2's `sim.py`/`fam.py` unchanged (reconciled to the engine in W2: F1.1 mean gap 0.0008R) on the
extended bars, only the label column swapped. Controls: W2's two (random in-regime same coin, same day other coin),
200 draws. N1/N2 controls: (a) the same plans entered at market (D-157 M arm), (b) N/A (the rule is every plan in
the regime). Risk 0.25% (paper route).
Pass rule = round 14's paper-route rule unchanged (design: >= 30 trades or 20 event days, mean > 0 with day-clustered
bootstrap 5th pct > 0, PF >= 1.2, positive at 2x, beats both controls; validation: >= 30 trades or 20 event days,
mean > 0, positive at 2x, PF >= 1.1, positive without best 3 coins and best 10 days, beats the in-regime random
control, positive in at least half of the chosen-label validation bear episodes it traded in). At most 3 finalists.

## Count
8 labels + 7 policies + 8 rules = 23 versions of 40. Sensitivity lines (no refill, 2x) are not versions. Any later
change is logged below as a deviation.

## Deviations
(none yet)
