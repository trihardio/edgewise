# Lab nq_shares: the Nasdaq Day Book in shares (round 23, 25 December 2026)

**Two survivors. The best use is not a new book but its day half ON TOP of the US books we already hold: planned growth 13.2 -> 15.6% (steady), 18.0 -> 20.4% (aggressive), 19.8 -> 22.0% (moonshot), with a smaller bad-case fall
(24.6 -> 23.0, 34.4 -> 32.1, 38.1 -> 36.0%).** The day half is flat every night, so it needs only the US account's unused day-time margin. And the whole book works from about $10,000 of QQQ shares instead of $310,000 for contracts.
The night half does not travel abroad.

## Rule (claim.py)
Everything is held in **QQQ**. Bars of five minutes, 09:30 to 16:00 New York; decide on a closed bar, order at the next one.
1. **Band and fade:** round 22's frozen rule (../round22/nq_day/report.md, points 1 to 3), worked out on QQQ and on SPY. The SPY part is held in QQQ at 0.8 of its size.
2. **Weights each January** from all earlier years: mean / variance of each piece; the band pieces add to 1, the two fades share 1. No opening-range piece (too small to be worth an order).
3. **Fewer orders:** trade only when the wanted position is 25% of the account or more away from the held one, or is zero. 2 to 3 orders a day instead of 19. Flat in the closing auction.
4. **Night (whole book only):** at 15:45 count how many of the last 15, 30, 60 and 120 minutes fell, on QQQ and on SPY; buy that share in the closing auction, sell in the opening auction. No night after a half session.
5. **On top:** day half at 1x the US money, cut to (1 - margin used by the other US books) / 30%. That cuts it on 13% of days (25% in the moonshot account).

Costs: IBKR tiered ($0.0035 a share, 35 cents an order at least, $0.0032 exchange and clearing), 1 cent a share a side by day, half a cent in the auctions, SEC and FINRA fees by date, 15% tax on dividends. Real spread from printed trades (spread.py): QQQ 1.0 to 2.5 cents, SPY 0.7 to 1.5; I pay half a spread or more.
Prices are LSE's one- and five-minute bars of the funds. Every day is replayed at today's share price ($680), so an account size means what it means now.

## Rolling chain (weights from earlier years only), 2020 to 24 December 2026, IBKR costs, 1x
| | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 | a year | Sharpe | worst fall | 2x costs |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Day half, $13,500 | +15.5 | +9.5 | +29.2 | +8.0 | +13.3 | +10.0 | +2.8 | 12.4 | 1.79 | -4.2 | 9.8 / 1.43 |
| Whole book, $25,000 | +49.3 | +19.1 | +27.1 | +13.8 | +28.5 | +17.5 | +12.1 | 23.5 | 2.07 | -8.3 | 20.8 / 1.86 |
| Night half, $25,000 | +31.4 | +7.4 | -2.1 | +5.3 | +14.5 | +5.8 | +9.9 | 9.9 | 1.19 | -11.9 | 9.1 / 1.09 |

2023-26: day half 8.5% (1.44), whole book 17.9% (1.77). Without the best year: 9.8% and 19.7%. Bills on the idle cash are not counted. At 2x leverage the day half ($25,000) made 29.6% with a worst fall of 8.6%, whole book 56.8% and 15.7% before the interest on borrowed nights; leverage is not an edge.
Day half: 1,193 traded days, 48% of them green, 54% of weeks, 69% of months, worst day -3.6%. Whole book: 1,563 days, 56%, 64%, 83%, -4.0%.

## Smallest account (a year / Sharpe)
| | $2,500 | $5,000 | $10,000 | $13,500 | $25,000 | $100,000 |
|---|---|---|---|---|---|---|
| Whole book, IBKR | 7.0 / 0.69 | 18.3 / 1.60 | 22.0 / 1.94 | 23.2 / 2.03 | 23.5 / 2.07 | 25.3 / 2.21 |
| Day half, IBKR | 2.3 / 0.36 | 9.4 / 1.34 | 11.5 / 1.66 | 12.4 / 1.79 | 12.3 / 1.82 | 13.7 / 1.97 |
- **$10,000 by costs. $25,000 by rule until the broker confirms:** the $25,000 day-trader minimum ended on 4 June 2026 (FINRA Notice 26-10), but brokers may take until 20 October 2027. I found no statement from IBKR. The steady plan holds 39% in the US, so $25,000 there means a $64,000 account.
- Without the 25% step IBKR's 35 cents eat it: 16 orders a day, Sharpe 1.48 at $25,000. With no commission $2,000 is enough, but a forum post says Alpaca opens no live accounts for Indonesia.
- QQQM is worse than QQQ: more shares, more cents. Steps of 15 to 35% all give 2.07 to 2.26, SPY part at 0.6 or 1.0 gives 1.99 and 2.14: nothing stands alone.

## In the whole account (round 22's own simulator, port2.py; $13,500 of US money)
| | six books: plan / bad fall | + day half on top, 1x | gain at the same fall | tested gain at equal swings | planned at 2x costs |
|---|---|---|---|---|---|
| Steady | 13.2 / 24.6 | 15.6 / 23.0 | +3.2 points | +2.9 a year (t 2.5) | 7.1 -> 8.5 |
| Aggressive | 18.0 / 34.4 | 20.4 / 32.1 | +3.6 | +3.5 (t 3.0) | 9.7 -> 11.2 |
| Moonshot | 19.8 / 38.1 | 22.0 / 36.0 | +3.2 | +3.1 (t 2.7) | 10.5 -> 12.0 |
Half size adds 1.6 to 1.8 points, 1.5x 4.5 to 5.1. The plan counts the day half at 5.2% a year, not at its tested 12.4 (hindsight factor 0.6, short history), against zero because it uses no money.
**The whole book with money of its own adds only 0.8 to 1.5 points:** it takes dollars from Engine A and Filing Drift. The night half beside the day half makes it worse than the day half alone.

## Luck
- Day half against another day's position path: 0 of 2,000 twins as good, on 2020-26 (2.22 against at most 1.38) and on 2023-26. Beta to QQQ 0.00.
- **Night half: 2 of 2,000 random nights as good on all years, but 226 of 2,000 on 2023-26.** Long every night made 1.26 there against 1.39. It is mostly "be long at night".
- 40 of 40 truncation checks clean (proof.py). 713 versions in trials.csv. The pieces are round 22's, unchanged; the step, the 0.8 and 15:45 were set here with all years in view.

## Fresh proof
- **Night half abroad: dead.** 20 index funds on their home exchanges, hourly bars 2024-26: nights after late selling beat the others in 10 of 20. Net Sharpe Germany 0.26, Nikkei -0.07, Hong Kong -1.36 (there it is the reverse, t -3.1), all together -0.15. The same coarse form still gives QQQ 1.09 and SPY 0.98. LSE has no Nikkei or Hang Seng, its DAX starts in 2025.
- **Day band on chips (SMH), never read before: holds.** Net Sharpe 1.06, 1.10 in 2020-22 and 1.03 in 2023-26; the "not after a big fall" filter lifts it from 0.70. On gold (GLD) it fails (-0.14). As a third market SMH adds nothing (t 0.3).

## Live price
1. **LSE's live stream** (free key, already behind the app's charts) or Yahoo for QQQ and SPY. **Shares make the delay harmless:** 15 minutes late costs the day half 1.1 points a year (12.3 -> 11.2, Sharpe 1.82 -> 1.78). Most of round 22's loss came from the night half trading late, and that now goes through the auctions.
   Its 15:45 decision does need a live price: decided 15 minutes earlier it falls from 1.41 to 0.83.
2. **Backup without a key: Binance's QQQUSDT and SPYUSDT perpetuals** (since April 2026, quote under a second old for QQQ, 7 for SPY). Decided there and traded in QQQ, 168 days: positions correlate 0.986, days 0.98 to 0.99. Price of it: 1.4 bp a day (t -1.6), perhaps 3% a year, perhaps nothing.
- Not checked: the delay of LSE and Yahoo in an open session (the US is shut today).

## What could break it
- **2026 is thin by day: +2.8%, +0.6% in the last 250 days at double costs.** 2022 was the big year.
- Margin: the room uses round 22's rates (3x funds 90%, small caps 50%, short 30%). IBKR's house rates were not checked. A position that is not closed at 16:00 is a margin call: send the closing order in advance.
- It is the same bet as the Nasdaq Day Book on paper now (daily 0.78, day half 0.57).

## Keep or drop (paper, from 4 January 2027)
- Keep the day half on 31 December 2027 if it is above zero after fees and its days correlate 0.95 or more with the evening replay. Drop it at any time at -8% from its top (twice the tested worst), or if real fills cost more than 2 cents a side over 60 sessions.
- Even with the planned edge a year ends below zero about one time in four, so one bad quarter decides nothing.

## Dead
Night half abroad. QQQM and SPYM. SMH as a third market. The night half as a use of money inside the account. Trading the book on Binance itself: the day half turns over roughly 1.5 times the account a day, 7 bp at 0.05% a side, against 6 bp earned before costs (an estimate, not a run).

## Files
fetch.py, yahoo.py, yahoo_etf.py, binance.py (data); shares.py (grid); book.py (orders and fees); small.py, claim.py (final rule); port.py, port2.py, last.py (whole account); margin.py, signal_source.py, proof.py, night.py, abroad.py, extra.py, chips.py, spread.py, stat.py. Tables in data/*.txt.
Returns, 1x after costs: `returns_day_half_on_top.csv` ($13,500, before the margin cut), `returns_nasdaq_day_shares.csv` ($25,000).
