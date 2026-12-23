# Review of lab "onchain" (round 20, 2026-12-23)

Both rules were rebuilt from their description with separate code (`drain.py`, `etf.py`) before the lab's code was opened. Data shared with the lab:
its stored DefiLlama balances and its stored ETF flow file. Prices and funding come from the project's Binance archive and fresh downloads.

| Claim | Lab | My rebuild | Verdict |
|---|---|---|---|
| Exchange drain, rolling best 5 | +10.1% a year, Sharpe 1.08, fall 9.4 | **+4.6%, 0.56, 11.6** (2024 -2.4, 2025 +12.7, 2026 +3.9) | WEAKER |
| ETF money, rolling best 10 | +9.5%, 0.43, 23 | **+5.2%, 0.32, 24.8** (2025 +8.2, 2026 +2.2) | WEAKER |
| ETF money, average of all versions, nothing chosen | +24.5%, 0.97 | +25.1%, 0.99, 24.8 (2024 from 20 March +9.4, 2025 +15.0, 2026 +47.4) | number holds, evidence thin |

No use of future prices, missing cost or wrong funding sign was found in either claim. The falls come from choices the description leaves open.

## 1. Exchange drain
**Timing is clean.** The balance dated d matches the 00:00 UTC price of day d (median gap 0.3%, against 2.5% for the end of the day) and trades 24 hours later.
One more day of delay leaves +3.5%, three days +2.1%, seven days -1.2%.

**Why 4.6 and not 10.1.** The lab's code gives its own file again, and its weights on my prices earn +10.4%, so prices, funding and costs agree. The gap is in the scores:
- The lab counts days without data as zero flow and carries a balance forward for up to 3 days; I leave them out. That moves my number to +7.2%.
- The rest is small score details that change which 5 of 90 versions are picked. The versions themselves agree (median correlation 0.85, average Sharpe 0.34 mine, 0.30 lab).
- The lab keeps only coins that *ever* held over $1M on an exchange, which looks ahead. It does not help: with the filter as known on the day, its own code earns +12.5%.
- 18 neighbours of the lab's settings earn +7.3% to +14.0%, median +10.5%. The lab's number is typical of its code, but not of the rule as written.

**Wider choice is steadier.** On my rebuild:

| | a year | Sharpe | worst fall | 2024 / 2025 / 2026 | 2x cost | alpha (t) | shuffled coin names as good, by Sharpe |
|---|---|---|---|---|---|---|---|
| best 5 (the claim) | +4.6 | 0.56 | 11.6 | -2.4 / +12.7 / +3.9 | +0.2 | +1.7 (0.3) | 3 of 45 |
| best 45 of 90 | +8.7 | 1.36 | 6.7 | +13.8 / +9.0 / +3.2 | +6.5 | +6.3 (1.7) | 0 of 25 |
| all 90, nothing chosen | +5.6 | 1.13 | 5.8 | +12.4 / +2.5 / +2.2 | +4.0 | +4.3 (1.4) | 0 of 25 |

Best 45 was looked at after the fact (I tried 1, 3, 5, 10, 20, 45, 90), so the fair number for the idea is between +5.6% and +8.7%. The lab's code shows the same: best 45 earns +7.3%, Sharpe 1.16.

**What still hurts it**
- Bybit carries it. Without Bybit: best 5 loses 6.1% a year, best half +3.8% (t 0.9), all versions +3.1%.
- Large coins do not show it: over $5M a day +0.2%, over $20M a day -2.6% (best 5).
- It fades: all 90 versions made +12.4% in 2024 and about +2% in 2025 and 2026. Treasury bills paid about 4.4%.
- None of the three rows above reaches t 2 after BTC, alts, momentum, low volatility, size and carry.

**Later corrections of the balances.** The lab said none could be measured. Ten archived defillama.com pages (2023-09 to 2025-04) hold the old history by chain. XRP, BTC, LTC, DOT, DOGE and
ATOM histories are unchanged; Cardano on Bybit differs on 6 to 12% of days. Totals fell 4 to 8% on Bybit and about 40% on Bitget, which fits the exchanges' own tokens
(MNT, BGB, KCS, GT) being taken out later: they are almost absent from today's files. Small coins on Ethereum cannot be checked this way, so that risk stays open.

**Other checks.** 66 of 390 coins used have since lost their Binance spot pair, so dead names are in. The biggest daily jumps (ALPACA, HIFI, HYPER, BAKE) are real; capping moves at 50% changes +4.6 to +5.4.

## 2. ETF money
**When the figure is final.** 224 dated copies of farside.co.uk were compared with today's DefiLlama history. In 2026 the total was final in 4% of copies at 02:00 to 04:00 UTC, 72% at 04:00 to 06:00,
82% at 06:00 to 08:00 and 95% at 08:00 to 10:00. The 04:00 entry, a third of the 648 versions, uses a number that did not exist yet, so I dropped it. On days with copies before 04:00 the vote had the other sign 24% of the time.
At 08:00 it had the other sign 6% of the time. The live book should enter at 08:00 at the earliest; 12:00 is safer.

**Why my chain differs.** Two things the description does not say: the track record starts on 20 March 2024, and the percentiles start after 40 days. With both, my code earns +10.1% (correlation with the lab 1.0),
and +11.7% without 04:00. Over 20 variants (5 start dates, best 5 to 50, no 04:00) the chain earns +3.3% to +17.4%, median about +10%. Best 10 on its own: +3.3, +3.7, +11.7, +5.3, +9.5 by start date.
So a start date moves the result by 8 points a year. At 2x costs my chain loses 4.3% a year, and 4 of 30 runs with the flows moved in time did as well as the chain of all 648 versions (+2.8%, Sharpe 0.27).

**The average of all versions** is the part worth paper money: +25.1% a year without 04:00, +11.5% at 2x costs, +13.7% without 2026, 0 of 30 time-shifted runs as good (that check used all 648 versions).
BTC lost 5.4% a year since 12 January 2024, and the book has no net exposure on average.
The flow adds something to price: the same votes on BTC's own move lose 15.7% or make 8.8%, and the vote keeps t 3.2 next to that move.
Limits: without its best 10 days it earns +2.8% a year; 2026 gives most of it; the t by year is 1.9, 1.1 and 2.0; the idea came out of a search with about 12,500 logged rows; and there are only 740 flow days.
The simplest form (average vote, 08:00, a third each) rebuilds at +59.8% a year with a 40% fall, but was written after seeing the data.

## Sameness
All rebuilt series are different from the 69 round 19 series. Closest: drain best half and Failed Bounce, 0.39 daily and 0.44 weekly. Drain and the ETF average: 0.0.

## Not checked
Binance's own balances (never downloaded), corrections to small Ethereum tokens, real fills in coins of $1M to $5M a day, and ETF revisions on days without an archived copy.

## Files
Returns (date, ret, 1x, after costs): `returns_exchange_drain_rebuilt.csv` (the claim), `returns_exchange_drain_half.csv`, `returns_exchange_drain_all.csv`, `returns_etf_flow_follow_rebuilt.csv` (the claim),
`returns_etf_flow_average_rebuilt.csv`. Code: `build.py`, `drain.py`, `diag_drain.py`, `broad.py`, `luck2.py`, `gap*.py`, `revise.py`, `etf.py`, `diag_etf.py`, `timing.py`, `pit.py`, `check_*.py`, run by `run1.sh` to `run5.sh`. Printed results: `data/*.txt`.
