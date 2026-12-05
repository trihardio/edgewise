---
type: research
status: done
tags: [research, crypto, idx, pump-and-dump, whales, news, protocol]
source: claude
updated: 2026-12-05
---
# Pump and dump strategies, round 1: whales, news and IDX gorengan

Rassam, 2026-12-05: "create multiple strategies to profit off of pump and dumps. research news too, and whales
positions, etc etc. make this profitable. grade B or better". Forecast given before the go: 1 Opus and 2 Sonnet search
agents plus 1 Sonnet edge critic, about the size of [[2026-12-04 Crypto strategies round 7, new sources]]; most likely
0-2 of 7 ideas reach B on held-back data. He chose "Full run".

## What this round starts from
- Price alone has no pump edge on crypto ([[2026-11-28 Crypto pump and dump study]], D-094): riding lost, the fade at
  the next open leaned positive but failed out of sample, funding ran 0.75-1.1% a day against shorts after a pump, and
  the worst 10% of fades went 41-89% against. That study's out-of-sample window (2024-11-19 to 2026-11-27) overlaps this
  round's crypto holdout, so the price-only part of the holdout is **already seen**. A crypto finalist therefore has to
  beat its own plain, price-only twin in the holdout, not only zero.
- [[Crypto Listing Decay Short]] (D-152, grade B on a date split) already shorts the fade of new listings. Ideas that touch new
  listings report their overlap with it.
- The IDX pump rule (`backtest/pumps.py`, `pump_expr`) and the reviewed list stay as they are
  (memory: pump-profit-mode-later). No IDX pump strategy has been tested before.

## Data that no earlier round used (all free, checked 2026-12-05)
| Source | What | Checked |
|---|---|---|
| data.binance.vision `futures/um/daily/metrics/<SYM>/` | every 5 min: open interest (`sum_open_interest[_value]`), top traders' long/short **position** ratio (`sum_toptrader_long_short_ratio`, the whale read), top traders' **account** ratio, all accounts' ratio (`count_long_short_ratio`, the retail read), taker buy/sell volume ratio | BTCUSDT files from 2020-09-01; WIFUSDT 2024-03-05 has 288 rows; HTTP 200 for 2021-12-15, 2022-06-01, 2024-01-01 |
| Binance announcement list (`bapi/composite/v1/public/cms/article/list/query`, catalogs for new listings and delistings) | listing, delisting and monitoring-tag announcements with release time | HTTP 200 to a plain request |
| Upbit public API (`api.upbit.com/v1/market/all`, candles) | KRW market list; the first KRW candle dates a listing | HTTP 200 to a plain request |

Live use is possible for each: Binance's `futures/data/topLongShortPositionRatio`, `globalLongShortAccountRatio` and
`openInterestHist` give the same series for the last 30 days. The main session checks that the archive columns equal
the live series before any holdout look; agents never read data from the holdout window for that check.

If a source refuses a plain script (403, captcha), it is not retried with a faked browser: use another open source and
say so (memory: blocked-sources-no-spoofing).

## Ideas, fixed before any search
| # | Market | Idea | Side | Agent |
|---|---|---|---|---|
| P1 | Crypto | Fade a pump only when whales cut longs (top-trader position ratio falls through the pump) while retail adds (all-accounts ratio rises) and open interest grows: the late longs are the fuel for the dump | short | Opus "whale" |
| P2 | Crypto | Join a pump only at its start, when whales led it: top-trader position ratio and open interest rose before price did | long | Opus "whale" |
| P3 | Crypto | Buy the rebound after a fast dump once open interest has flushed and funding is negative (shorts crowded) | long | Opus "whale" |
| N1 | Crypto | Short after a Binance delisting or monitoring-tag announcement (holders must sell) | short | Sonnet "news" |
| N2 | Crypto | Trade the move after a Binance or Upbit KRW listing announcement; both sides tested | both | Sonnet "news" |
| I1 | IDX | Buy the first ignition day of a gorengan pump (big up day on many times the usual value) while it is still fillable, ride it, sell on the first sign of the turn | long | Sonnet "idx" |
| I2 | IDX | Buy the bounce after a pumped stock has dumped through limit-down days | long | Sonnet "idx" |

IDX is long only (no retail short selling). Every crypto idea may be long or short, as stated.

## Windows, fixed now
**Crypto:** training from the start of each source to 2023-03-31; a gap of at least 30 days (or the longest hold);
validation 2023-05-01 to 2024-06-30; **holdout entries 2024-07-01 to 2026-11-27**. Training is shorter than round 7's
because the metrics archive starts in 2020-09 for BTC and later for most coins. No agent loads, prints or scores a bar,
metric or funding settlement stamped on or after 2024-07-01. Announcement lists may be fetched whole (they are dates, not
outcomes), but no price reaction after 2024-06-30 is read.

**IDX:** training 2015-01-01 to 2020-12-31, validation 2021-01-01 to 2023-12-31, **holdout entries 2024-01-01 to
2026-11-27**. 2015 is the first year with a real open price on Yahoo's IDX bars (round 6). Design covers the symmetric
limits before March 2020, the 7% ARB from 9 March 2020 to June 2023 and the return to symmetric limits; the holdout
holds the Full Call Auction board (from 25 March 2024, 10% limit) and the 15% ARB from 8 April 2025 (press reports:
bisnis.com 2022-06-17 and 2022-12-28, cnbcindonesia.com 2025-04-08, voi.id on FCA; not yet checked against BEI's own
rulings). No agent loads an IDX bar dated on or after 2024-01-01.

## How IDX price limits are modelled
No rule table: the bars say when a stock was locked. A bar with high = low that moved 7% or more from the prior close is
a locked day. Buying on an up-locked day, or selling on a down-locked day, does not fill: the order waits for the next
bar that is not locked on that side, at its open. Entries are at the next open after the signal (the engine's rule),
never at a locked close. Today's listing only: stocks delisted since are missing, which flatters long pump trades (the
pumps that ended in a delisting are not there). Which stocks sat on the FCA board on which day is not in free data, so
FCA days cannot be marked. Both caveats go into every IDX result.

## Choosing (same bar as rounds 6 and 7)
Versions are built on training only; validation only picks survivors. Every version is logged, failures included, and
the count is reported. A finalist must, on validation:
- beat at least 95% of 200 random draws in both the *any day* and the *same day* checks, with the same exits;
- have a t-statistic of at least 2.5 on mean R by entry day and be positive in each validation year;
- stay positive one parameter step away, without its best 3 symbols, without its best 3 months, and at 2x costs;
- for P1-P3: beat its plain twin (the same rule and exits without the whale or flow condition);
- for N2: report its overlap with Listing Decay Short; above 50% of trades shared, it gets no separate look;
- report win rate, break-even win rate, trades a year, demo-account return and drawdown, and the average net move a
  trade against the targets in memory trade-return-targets.

At most 2 finalists per agent. Crypto targets are 2R or more, or no fixed target with a trailing exit (D-109, D-110).
Managed exits (partial at +1R, break-even, SL+) are tested beside the plain exit every time (D-119).

**What the live app needs.** A finalist is written in the DSL (`docs/strategy-dsl.md`) with indicators under 499 bars.
Each new input gets an exact causal definition from the agent; the main session adds it to `src/` with a causality test
before the holdout look. Agents never edit `src/`, `config/`, `strategies/` or the vault.

## Holdout look and what may go live
The edge critic attacks every finalist first; a finalist it rejects for lookahead or overlap gets no look. The main
session then looks once at each frozen finalist (sha256 logged in `data/results/research/pump_round1/looks.json` before
any number is computed; a second look is refused), at 1x and 2x costs with both random checks and, for P1-P3, the plain
twin in the same look. Grade = the app's `grade.grade_result` on a date split (design trades in sample, holdout trades
out of sample), and the app batch where its own split can grade.

A finalist becomes a strategy file at `backtesting` status (forward test) only if, in the holdout: grade B or better,
positive at 2x costs, beats both random checks and, for P1-P3, beats its plain twin. A C is reported with its numbers
and left to Rassam. A pass earns a forward test, not a claim of edge. No gate, cost, grade rule or window changes after
this note.

Code: `scripts/research/pump_round1/<whale|news|idx>/`. Logs: `data/results/research/pump_round1/<whale|news|idx>/`.

## Results (2026-12-05)

**Verdict: no finalist from any of the 7 ideas. No strategy reaches B, or any grade, from this round.** By the rules
above, nothing went to the edge critic and no holdout was looked at: the 2024-26 crypto and 2024-26 IDX windows stay
unread for these ideas. Nothing here is an edge, and no strategy file was written.

| # | Versions | Furthest it got | Why it stopped |
|---|---|---|---|
| P1 whale-filtered pump fade (short) | 5,184 (of 8,604 whale) | best validation: 79 trades, +0.088R, t 1.57, win 68% vs 62% break-even, demo +6.7% / -5.0%, beats its plain twin (-0.214R) | fails training (no version at t 2, most 52 trades); goes negative without its best 3 months (-0.067R) and one step away on open interest (-0.464R) |
| P2 whale-led pump start (long) | 69 training survivors | training +0.17 to +0.80R on 30-61 trades | all 69 negative on validation (-0.279 to -0.006R); 60 of 69 below their plain twin |
| P3 dump rebound after an OI flush (long) | 2,592 | best validation: 105 trades, -0.030R | fails training (no version at t 2); below its twin (+0.056R) |
| N1 delisting / monitoring-tag short | 218 (news total) | best t 2.49 on 13 trades over 4 announcement days, all in 2024 | too few events before the holdout: delisting notices go back only to 2022-02 and most events are 2024-26; the per-year and without-best-3-coins checks fail |
| N2 Binance / Upbit listing (both sides) | in the 218 | Upbit short: validation +0.30 to +0.34R, t 0.4-0.5 | Upbit long negative in all 24 training cells; the short is negative in 2023 and without its best 3 coins (-0.26R); 4% overlap with [[Crypto Listing Decay Short]] |
| I1 IDX ignition ride | 4,608 (of 6,144 IDX) | best training +0.20R, 129 trades, t 0.92 | buying the next open loses before costs (-0.78% to -1.83% open to close on the fill day); validation +0.04R, t 0.17, -0.22R at 2x costs |
| I2 IDX bounce after the dump | 1,536 | best training 34 trades, +0.59R | under the 100-trade floor in training; validation -0.44R, t -3.46 on 109 trades: dumped stocks kept falling |

Counts: 8,604 whale versions, 218 news versions, 6,144 IDX versions (each also scored under the app engine's flat
10 bps, as a sensitivity). Every grid was frozen before scoring: whale `cells.json` (sha256 9af2e196…, saved 01:55,
first score 02:08), news `prereg.json` (496b9efe…, 01:43:21 before 01:44:02), IDX `prereg.py` (a3e4f585…, 01:44:11
before 01:45:50). Each loader asserts its cut date. Engine checks: whale 131 of 131 trades against `engine.run`
(max |ΔR| 0.0004), IDX 3,050 trades within 1e-6.

What the round measured, beyond the verdict:
- **Retail leans short into crypto pumps, not long.** Through a 24 h pump the all-accounts ratio fell in over 90% of
  training events (median -60%), so P1's "retail adds" setup is rare.
- **Whale data is thin before 2023.** The top-trader ratios are empty for 84% of 2022's rows. Only 91 of 546 training
  pumps had a whale reading. Open interest and the retail ratio are complete from 2021-12, and only BTCUSDT has files
  before 2021-12-01. Archive and live series agree at the same stamp (main-session check on BTCUSDT and DOGEUSDT,
  2026-12-03: open interest exact, ratios within a median 0.001-0.016%, correlation 1.000; rows unsorted in the files).
- **IDX locks barely bind on liquid pumps.** 1 entry waited on an up-lock; 28 of 221k training exits and 360 of 269k
  validation exits waited on a down-lock. The 7% rule under-counts: 640 flat bars at -6% to -7% against 101 counted locks.
- **Managed exits hurt the IDX ride** (plain +0.20R, break-even -0.06R, partial -0.11R, SL+ -0.03R).
- **Delisting shorts are the one idea the data could not judge**, not one it rejected: the sample before the holdout is
  13-19 trades. Testing it needs a new protocol (rule frozen from 2022-24 only, one look at 2024-26, or a paper
  forward test), which is Rassam's call.

Caveats: today's IDX listing only (delisted pumps missing, which flatters longs); FCA-board days unknown; Binance
catalogs 93, 157 and 128 and the article-body endpoint answered 429 and were not retried with a disguise, so spot
pair removals were dated from the spot archive; Upbit's notice list is thin in 2021-22 and lacks delisted markets;
fills at bar opens with 10 bps slippage flatter trades in coins that are pumping.

Reports: `data/results/research/pump_round1/{whale,news,idx}/report.md`. Whale metrics cache:
`data/cache/binance_vision/metrics/`. Decision: D-155.
