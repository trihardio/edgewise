---
type: research
market: [crypto, idx, us]
tags: [research, backtest, crypto, idx, us, round-16, low-timeframe, near-miss, noise-band, five-passes]
source: claude
updated: 2026-12-22
---
# Strategies round 16: route C, the near-miss bleed, every coin and five passes (2026-12-22)

Rassam, 2026-12-22: "another round of improving all of the strategies, mostly crypto and Indonesian stocks ... the
forward testing is all red, stop loss after stop loss ... think of why you can't improve it, then ... use route C ...
research very popular and profitable people ... check out Powell Trades, his silver bullet on NASDAQ ... experiment
with 1 minute, 10, 15, 30 minute trades ... at least a grade B." Then: "backtest it on crypto ... any and all of the
coins listed in Bybit and Binance ... refine them 5 times in a row", and, asked what "decreases" meant: "yes i meant
improves by at least 5% now".

Briefs and every file: `scripts/research/round16/` (`BRIEF.md`, `PHASE2.md`, `STATE.md`; a `HANDBACK.md` per
workstream). Three Opus labs, two Sonnet scouts, one Sonnet data worker, two Opus phase 2 workers. Decisions:
[[Decision Log]] D-206 and D-207. Ledgers: [[IDX research ledger]], [[Crypto research ledger]].

## Verdict
- **One change wired:** the IDX bot no longer buys near-misses (D-206). That was the red in the IDX forward test.
- **No new rule passes the paper rule and none reaches grade B**, in any market.
- **Nearest:** NQ/ES noise-band intraday momentum (12 of 13 paper items) and an IDX tight-pivot breakout (C2-5).
- **Unfinished:** the crypto five-pass run stopped at the usage limit before its final read (`STATE.md`).

## Why IDX was all red
- 44 of the 45 IDX paper positions came from the near-miss route (D-193): scan rows at 70% of conditions that had not
  fired. IHSG is in the bear label, so the strategies themselves fire nothing. Closed near-miss trades: 21, 1 win, -17.2R.
- What the 45 were missing: the bear-market gate 21, the breadth gate 21, the Rp 12 bn floor 18, the trigger
  `close > year_high` 17.
- History (2002-26, live path through the official engine, nothing tuned): over 90% of the rows the route buys miss
  the entry trigger. Those make -0.410R (design) and -0.088R (2018-26), -1.07R and -0.33R at 2x costs. Every fired
  bar makes +0.48R and +0.60R (+0.10R and +0.37R at 2x; lead's recount).
- No faster market-turn label beats the bull-only gate (follow-through day, breadth thrust, washout reclaim); all
  three lose in the 2026 bear.
- 1 to 30 minute IDX trades: the round trip is 1.3-1.6x the median 60-minute range and 2.2-3.2x the 15-minute range.

## New rules tested
| Market | Rule | Old data | New data | Verdict |
|---|---|---|---|---|
| NQ/ES | Noise-band intraday momentum (Zarattini, Aziz, Barbon), 30-minute checks | +0.107R, 2,472 trades, PF 1.23 | +0.075R, 1,639 trades, PF 1.17, positive in 2023, 2024, 2025, 2026 | fails 1 of 13: -0.032R without its best 10 days. Not grade B (PF 1.3, +0.15R, drawdown) |
| NQ | Powell Trades' "10 AM key open" model (his videos; no source of his calls it a silver bullet) | +0.002R gross, -0.077R net; his own filters -0.130R | not read | fails on design |
| NQ | ICT Silver Bullet windows, literal | best +0.013R, bootstrap 5th pct negative | not read | fails |
| NQ/ES | Opening-range break with a cost cap | +0.104R, fails bootstrap and PF | +0.007R (PF 1.01) | fails |
| IDX | C2-5: Minervini trend template, tight-pivot buy stop, 50-day trail | +0.532R, 299 trades | +0.447R, 223 trades, PF 1.59, +0.101R at 2x | fails: -0.322R without its best 5% of stocks, 62% of years positive, -0.91R in the 2026 bear. Grade C |
| IDX | Kullamagi breakout, 8 versions | -0.46R to -0.94R | not read | fails on costs |
| Crypto | Noise-band trend days on BTC/ETH/SOL, 1m to 30m, 12 versions | -0.053R to -0.296R; gross about 0% against a 0.14% round trip | not read | fails |
| Crypto | Condor only when implied volatility is rich against a forecast | +0.076R (130), +0.106R (81) | -0.017R (25), -0.167R (4) | fails |
| Crypto | Trade a break of the forecast band, 15m | -0.063R to -0.202R | not read | fails; the band holds 82-83% but a break has no direction |

Book-level, in-sample: sizing the three passing crypto rules by equal risk gives +58.0% against +45.4% (2024-07 to
2026-10), drawdown -5.5% against -8.7%. It puts four times more on the V36 condor, whose own record is thin; not wired.

## Five passes at the 5% bar (phase 2)
A pass counts only when the change improves the half of old data that picked it by 5% or more AND moves the other
half the same way, with trades a year down no more than 20%.

| Strategy | Passes counted | Start, new data | After five passes, new data |
|---|---|---|---|
| NQ/ES noise-band | 0 of 5 | +0.075R, PF 1.17 | unchanged |
| NQ/ES opening range (candidate) | 1 of 5 | +0.007R, PF 1.01 | +0.053R, PF 1.07 |
| Crypto, Listing Decay Short on every coin | 3 of 5 (unreviewed) | final window unread | final window unread |
| Crypto, noise-band on every coin (candidate) | 1 of 5 (unreviewed) | unread | unread; still -0.13R and -0.18R on old data |

Noise-band on NQ earns about 0R on one half of the old data and +0.23R on the other: a few trend days carry it, so
every change that lifted one half hurt the other. The opening-range gain shrank from +0.14R and +0.25R on old data to
+0.05R on new.

## Why the crypto calls looked bad (282 paper calls, one falling tape)
- 48 trades came from watch-only rows (retired ICT and Donchian): -18.16R in 3 days; 29 were Rassam's own presses.
  Without them the crypto book is +12.8R, not -5.3R.
- The +29.7R on intraday limit shorts was 7 falling days; history has those plans losing every year (D-175 stays).

## Data built
Every coin on both exchanges: Binance 682 coins (165 dead), Bybit-only 174 (143 dead), 1h and 15m bars and funding,
2020-01 to 2026-11-30 (`scripts/research/round16/p2_data/`). Faults: the Binance archive writes flat zero-volume bars
after a delisting (9% of 1h bars; `panel.load` cuts them); the old research coin list had dropped 24 real coins; 51
coins lack five days in early 2022. Bybit's API does serve delisted perps (`status=Closed`).

## What could not be judged
- The crypto five-pass run's final read and the independent reviewer (usage limit).
- IDX has no delisted stocks in its panel; the episodic pivot could not be tested (Yahoo opens copied from closes 2006-14).
- The trader records behind the sources (US Investing Championship, Kullamagi) come from compilation sites.
