# Round 15 W3: event-driven crypto trades at minute resolution. Pre-registration

Written 2026-12-13 before any return of any event below was read. What had been read before: event titles and
timestamps, perp first-trade hours, event counts (events.py), the ledger rows R11-1, R12-7, A52, B04, B24, the
delisting-short note and its holdout JSON (avg R by type and year, the "+3.15R one bar earlier" figure). No minute
path of any event was read in this round. The round 10 and round 11 minute tables exist on disk and were NOT opened.

## Splits (brief, fixed)
Design = events before 2023-01-01. Validation = 2023-01-01 to the last event with a complete window (2026-12-11),
scored as a whole and per year 2023, 2024, 2025, 2026. The validation years were read by earlier rounds for other
rules: the delisting notices (round 10 holdout 2025-26, round 12 Bybit/OKX), Upbit notices (R11-1 holdout 2024-07 to
2026-10, A52 validation 2023-05 to 2024-06), Monitoring tags (round 10). There is no clean holdout; the paper forward
test is the held-back test.

Event counts (events.py, independent UTC days in brackets), design / validation:
A delisting notices 16 (12) / 156 (60); F1 perp launch on a coin already on Binance spot 104 (100) / 113 (97);
F2 Binance spot listing of a coin with a perp 1 (1) / 34 (30); F3 Upbit KRW listing 14 (10) / 138 (127), Upbit
caution 4 (4) / 47 (43); F4 first Monitoring Tag 0 / 106 (26), tag removal 0 / 7 (5), Seed Tag removal 0 / 23 (8);
F5 HODLer / Launchpool / Megadrop of a coin with a perp 0 / 33 (33).
Consequence, declared now: only F1 has the >= 20 independent design event days the pass rule needs. F2 to F5 cannot
pass under the fixed split whatever their numbers. They are run as declared versions and reported, plus a SECONDARY
read (2023-2024 vs 2025-2026) that is labelled "not a pass route" everywhere it appears.

## Common machinery
- Data: Binance USDT-M perp 1m klines from data.binance.vision daily zips (monthly zip, then public REST
  fapi/v1/klines as fallbacks), cached under data/ in this folder. Bar sanity per family before any result: flat bars,
  zero opens, missing minutes, by year.
- Event time: Binance releaseDate (ms) or the live parser's max(releaseDate, publishDate) for delistings; Upbit
  first_listed_at (s); for F1 the first traded 1m bar of the perp (the launch).
- Signal bar = the 1m bar that holds the event time. Latency L (bars) >= 1: entry at the OPEN of the bar that starts
  at floor(event, 1 min) + (1 + L) minutes.
- Walker (1m): entry at the entry bar's open with slippage against; stop and target checked on every 1m bar from the
  entry bar on; stop first when one bar touches both; a bar that opens past the stop (target) fills at its open; time
  exit at the open of the exit minute; a gap of > 24 h in bars = halted, exit at the last close. Managed variant: half
  off at +1R, stop to entry price from the bar after +1R is touched.
- Costs: taker 0.05% a side and 30 bps slippage a side on every taker fill (stricter than the alts tier's 10 bps,
  equal to the delisting short's own costs: event minutes trade with wide spreads). Limit entries: 0.02% maker fee,
  no slippage, filled only when a bar trades 0.1% through the limit. Funding: real Binance settlements in
  (entry, exit]; fallback 0.01% per 8 h against the position where no record covers the hold (said so). 2x run:
  fee, slippage and paid funding doubled.
- R = net return / S, S = stop distance as a fraction of the entry fill.
- Regime: the shared crypto label (scripts/research/round14/regimes_crypto.csv, BTC daily bull / mixed / bear) of
  the last daily bar closed before the event, and fast_bear (BTC close > 15% below its close 30 days earlier).
- Statistics per cell: trades, independent days, win %, break-even win % (mean loss / (mean win + mean loss)), mean R,
  profit factor, 1x and 2x, day-clustered bootstrap 5th percentile of mean R (5,000 draws), by year, by regime.

## Part A: timing of the two live event shorts (frozen exits; timing only)
Rule (strategies/crypto-delisting-notice-short.yaml, unchanged): short the Binance perp after a Binance delisting
notice (spot or perp; tags excluded), stop = entry + 2 x ATR24 (mean true range of the 24 hourly bars closed when
the notice came, round 10 lib.Coin.atr24), no target, time exit 72 h after entry. Events: the live parser's own list
(binance_notices.delistings(fetch=False)), perp traded in the 24 h before the notice and at the entry.
Cells (9):
- A-H: research entry (open of the first 1h bar starting >= notice + 5 min), stop checked on 1h bars (round 10's
  simulator semantics, rebuilt from my 1m bars). Reconciliation cell.
- A-R: same entry, stop checked on 1m bars (the minute-level stop check = A-R minus A-H, paired).
- A-B: the bot as it runs (bot.py: a check every 60 min at an arbitrary phase; the scan lists the signal only while
  the notice bar is the last closed 1h bar): entry = research entry + phase + 5 min processing, phase in
  {0, 5, ..., 55} min, the cell's R per event = the mean over the 12 phases.
- A-L1, A-L2, A-L5, A-L15, A-L30, A-L60: entry at latency L after the notice's signal minute, 1m stop.
Listing Decay Short: its trigger is a UTC daily close (a down day at age 10-24 days), not a timestamped event, so it
has no announcement latency to measure; declared out of scope (its stop runs on daily bars and 60-day holds).
Change rule for Part A (decided now): propose a 30-second poll entering at L = 1 only if A-L1 beats A-B on design AND
validation at 1x and 2x, and the day-clustered bootstrap 5th percentile of the paired difference (A-L1 minus A-B) on
validation is > 0. Otherwise no timing change. Never a change to the exits.

## Part B: new event families (holds minutes to 24 h)
Stops: F1 S = Binance spot daily ATR14 / spot close, from the 14 daily bars closed before the launch day, clipped to
[2%, 25%]. F2-F5 S = 2 x ATR24 / price (same ATR24 as Part A; 1 x ATR24 for the 60-minute long versions).
Target 2R unless stated (planned R:R 2, the crypto R:R rule's minimum).

| ID | Family | Side | Entry | Exit |
|---|---|---|---|---|
| V1 F1-S15 | perp launch | short | market, L = 15 after the launch minute | stop S, target 2S, time = launch + 24 h |
| V2 F1-S60 | perp launch | short | market, L = 60 | as V1 |
| V3 F1-S15M | perp launch | short | as V1 | half at 1R, stop to entry; time launch + 24 h |
| V4 F1-SL | perp launch | short | sell limit at close(launch+15) x (1 + S/2), live launch+16 min to launch+6 h | stop fill x (1+S), target fill x (1-2S), time launch + 24 h |
| V5 F1-SS | perp launch | short | sell stop at the low of the first 60 launch minutes, live launch+60 min to launch+12 h | as V4 |
| V6 F1-L1 | perp launch | long | market, L = 1 | stop S/2, target S (2R), time launch + 60 min |
| V7 F2-L1 | Binance spot listing, perp exists | long | L = 1 | stop 1 ATR24, target 2R, time 60 min |
| V8 F2-F60 | same | short | L = 60 | stop 2 ATR24, target 2R, time event + 24 h |
| V9 F3-L1 | Upbit KRW listing | long | L = 1 | stop 1 ATR24, target 2R, time 60 min |
| V10 F3-F60 | Upbit KRW listing | short | L = 60 | stop 2 ATR24, target 2R, time event + 24 h |
| V11 F3-C1 | Upbit caution | short | L = 1 | stop 2 ATR24, target 2R, time event + 24 h |
| V12 F4-T1 | first Monitoring Tag | short | L = 1 | stop 2 ATR24, target 2R, time event + 24 h |
| V13 F4-SR1 | Seed Tag removal | long | L = 1 | stop 2 ATR24, target 2R, time event + 24 h |
| V14 F5-L1 | HODLer / Launchpool / Megadrop, perp exists | long | L = 1 | stop 1 ATR24, target 2R, time 60 min |
| V15 F5-F60 | same | short | L = 60 | stop 2 ATR24, target 2R, time event + 24 h |

What is new against failed parents: R11-1 (Upbit notice short, 1h bars, 7-day hold, no stop; failed) -> V10, V11
use minute entries, a stop and a 24 h cap, and V9 the long side in the first hour. B04 tags (72 h, -0.00R on 76
holdout tags) -> V12 minute entry and 24 h. Round 8 perp-only listings (daily) -> F1 is coins already on spot, minute
resolution. A52 N2 (daily / hourly listing study) -> minute resolution.

Round 2 (design only, F1 only, at most 8 versions, only for an F1 version with design mean R > 0 at 1x and 2x and
PF >= 1.2): L in {5, 30} on its entry type; a regime gate chosen on design numbers only (reported both ways); hold
12 h; target 3R; managed exit. Each counts toward the 40. Total budget: 24 round 1 + at most 8 round 2 = 32.
Finalists: at most 3, F1 only (F2-F5 cannot pass). One validation read each, then years, controls, Monte Carlo, demo.

## Controls (finalists, design and validation)
(a) Random in-regime: the same perp, same side, same UTC entry hour and minute, same regime label, same exits and the
same S method, 5 draws per event from days [event + 8, event + 90] for F1 (no perp before launch) and
[event - 60, event + 60] excluding 7 days around any event of the family on that coin for F2-F5.
(b) Shifted signal: the event time + k days, k uniform in 1..7, 3 draws per event.
"Beats" = event mean R minus control mean R > 0 AND the day-clustered bootstrap 5th percentile of the paired margin
(event R minus its own draws' mean) > 0. Stricter than the brief's wording, never looser.

## Pass rule (brief D-188; stricter where stated)
Design: >= 20 independent event days; mean R > 0 with day-clustered bootstrap 5th pct > 0; PF >= 1.2; mean R > 0 at
2x; beats both controls. Validation: >= 20 event days; mean R > 0; > 0 at 2x; PF >= 1.1; > 0 without its best 3
coins and without its best 10 days; beats control (a); positive in >= 3 of the 4 validation years it traded (2026 only
with >= 10 trades). Targets reported, never forced: win % with break-even, R:R >= 2, trades a year, net % a trade.

## Monte Carlo and demo (finalists)
5,000 day-clustered draws: 5th/50th/95th pct of mean R, total R, max drawdown at 0.25% and 1% risk, P(-5R before +5R);
same-day order shuffle for the demo. Demo: 100,000 USDT, 0.25% and 1% risk, config/risk.yaml limits (max open risk
5%, daily loss 3%, position <= 20% of equity, one position a coin), 1x and 2x.

## Causality
One F1 signal and one Part A signal recomputed from data truncated at the signal bar must give the same entry, S and
stop (selftest in lib.py).
