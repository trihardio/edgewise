# W3 IDX: hand-back (saved by the lead, 2026-12-22)

**Verdict: the IDX bleed comes from the bot buying near-misses. On 24 years of history that route loses in every
class, regime and liquidity band. No new IDX strategy passes, and no faster regime-turn label helps. The only change to
make is defensive: switch near-misses off.**

Files: `report.md`, `changes.md`, `PREREG.md` and `PREREG_C.md` (both hashed before any result, hashes check OK),
`DEVIATIONS.md` (6 items), `out/`. Versions used: 26 of 40 (Part B 3, Part C 23). Part A is a measurement of the live
path, with nothing tuned.

## Part A: the live near-miss route replayed on history
Built through the official engine (the patched simulator matches the plain engine exactly) on 8 daily and 8 hourly
rules. Mean R per trade, 1x costs [2x]:

| class | daily design | daily validation 2018-26 | per year |
|---|---|---|---|
| Fired | +0.598 [-0.407] | +0.097 [-0.167] | |
| Missing only confluences | +0.276 [-0.297] | +0.016 [-0.187] | |
| Missing a gate | -0.092 [-0.768] | +0.098 [-0.103] | |
| Missing the trigger | -0.410 [-1.067] | -0.088 [-0.327] | ~2,900 buys |

Near-misses by regime:

| window | bull | mixed | bear |
|---|---|---|---|
| daily design | -0.40 | -0.26 | -0.42 |
| daily validation | -0.10 | +0.09 | -0.10 |

- Hourly near-misses: -0.13R [-0.39] in 2020-23 and -0.49R [-1.67] in 2024-26.
- The replay matches the live book: in the 2026 bear, hourly near-misses make -0.96R a trade at 2x costs; the live
  paper book's 17 intraday closes made -0.96R a trade.
- Demo account (Rp 100 m, validation, 1x costs):

| book | daily | hourly 2024-26 |
|---|---|---|
| fired + near-misses (today's bot) | -75.6% | -83.9% |
| fired only | +8.3% | -17.5% |

- No near-miss class passes the preregistered rule, so the scan and bot rule is: buy and list fired setups only.
- Stocks under Rp 1 bn a day lose at 2x costs, fired and near-miss, so they leave the bot's universe.

## Part B: faster turn labels
Follow-through day, breadth thrust and washout reclaim each return less than the current bull-only gate (G2) on design
and draw down deeper, so none is adopted. All three lose in the 2026 bear: -0.31R, -0.73R and -0.15R a trade. The
follow-through label is switched on right now.

## Part C: finalists, all failed

| | C2-5 (Minervini template + VCP buy stop, SMA50 trail) | C2-5 + R-squared filter | C2-1 |
|---|---|---|---|
| design trades, mean R [2x] | 299, +0.532 [+0.118] | +0.859 [+0.409] | |
| validation trades, mean R [2x] | 223, +0.447 [+0.101] | | +0.018 |
| validation PF | 1.59 | | |
| win rate (break-even) | 22.9% (15.7%) | | |
| demo account, validation | +204% (DD -14.9%) | | |
| result | fails | fails | fails |

- C2-5 fails because a few stocks and days carry it (-0.32R without its best 5% of stocks, -0.47R without its best 10
  days), only 62% of years are positive, and it lost -0.91R a trade in the 2026 bear. Official grade C, not B.
- C2-5 + R-squared fails at 2x costs (-0.001R).
- The Kullamagi breakout fails on costs: stops a day's range wide, 9-21% win rate, about -0.9R a trade.
- The episodic pivot has too few readable gaps: Yahoo opens are copied from closes in 2006-14.

## Part D: 1-30 minute trades
The round trip (0.40% fees plus a tick each side) is 1.0-1.9% of price, which is 1.3-1.6x the median 60-minute bar
range and 2.2-3.2x the 15-minute range on 2021-23 one-minute bars. No tick band or liquidity tier has room, so there is
no open idea at those timeframes.

## Changes (`changes.md`)
1. Set `forward_bot.idx.near_miss: false`, measured above. Round 15's one-clause fix is not enough: it skips only rows
   missing the regime gate, and over 90% of near-misses are missing their trigger instead.
2. Add `forward_bot.idx.min_value: 1000000000`, checked in `why_not`.
3. Screener and Brief: list unfired rows as "setting up, not a trade", never as picks.
4. No YAML change and no paper route this round. A Rp 5 bn floor would do better still (fired setups +50.3% / +13.2%
   at 1x / 2x), but D-196 declined it; it is Rassam's call.

## Faults found
- Round 14 W1's `prime_regime` now pins wrong labels, because `regime._MEMO` holds closes. Round 15 W5's pin was used.
- ATR stops collapse to about 0.1% on flat, untraded bars. Trades with a stop under 1% were dropped (deviations 4, 6).
- The Part A accounts use 20 same-day orders, not 200, and no lot rounding.
- The panel has no delisted stocks, so survivorship bias remains.
