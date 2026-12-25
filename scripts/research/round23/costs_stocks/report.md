# Lab costs_stocks: cheaper trading in the stock books that run (25 December 2026)

## Verdict
**Three plain rules save real money. Together they add 0.2 to 0.3 points of planned growth a year to the six-book portfolio at normal costs and 1.1 at double costs, or 0.7 / 1.4 if the closing auction is as cheap as the data says.** Cheaper stock trading does not
change the portfolio by itself: the two IDX books are 26% of the money and Filing Drift 31 to 39%.

1. **IDX Vote Book: trade only to the edge of a 2.5% band.** Every year since 2015 the January choice was 2.5%. A holding that is 2.5% of the account away from its target is brought back to 2.5% away, not to the target. New names are bought in full, dropped names sold in full.
2. **IDX Neural Three: hold the average of six versions** (3, 4 and 5 names, each looked at every 5 and every 10 sessions, on all start days, kept while in the best 4 x names) and trade to the edge of a 4% band.
3. **US Filing Drift, fresh news: sell in the closing auction and hedge with TWM.** The auction order pays commission, not half a spread. TWM (a fund that is twice short small companies) is bought with idle money in place of the IWM short.

## What every book pays (one simulator per book, normal costs)
| Book | Traded a year, x the account | Cost, points a year | What cheaper trading does |
|---|---|---|---|
| Vote Book sooner | 9.2 | 6.8 (fees 1.8, ticks 5.0) | rule 1: cost 4.8 |
| Neural Three, five weekdays | 15.4 | 11.3 (3.1, 8.2) | rule 2: cost 6.6 |
| Neural Rank (ten) | 7.6 | 5.7 | averages and bands: nothing (-0.09 to +0.01 Sharpe) |
| 52-week Leaders (ten) | 11.0 | double costs take 11 | the average of 40 versions: nothing (-0.08 to -0.14) |
| Rescue, Trend State | not run here | double costs take 5 (round 22) | not tested |
| Nine Books | not run here | not known | not tested |
| Leveraged Engine A (B not run) | 45 | 2.2 | wider bands -8 to +1.2 a year (t 1.2): leave it |
| Filing Drift fresh, hedged | 9.0 | 5.5 spread and commission, 0.4 worse opening, 0.55 short | rule 3: 3.2 to 3.6 and 0.33 |
| Crowd Clock | 10 | 0.5 | bands lose 0.1 to 2.2: leave it |
| Auction Clock | 69 | 3.4 | bands lose; 5 bps a side is a harsh charge for TLT |
| Discount Snapback | 187 swaps | 21.5% at the tested spread, 14.5% at the 0.45% Yahoo shows | a swap bar of 4x costs instead of 2x: 14.6%, and 9.3 against 2.4% at twice that spread |

## 1. Vote Book, trade to the edge (WIN, a change to `idx_vote_early.py`)
3 January 2011 to 21 December 2026, repaired table, orders at the day's average price where Yahoo's open is doubtful (nearly all of 2013-24, a third of 2025, a quarter of 2026), one tick a side. Band picked each January on earlier years.

| | a year | Sharpe | fall | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 18 | 19 | 20 | 21 | 22 | 23 | 24 | 25 | 26 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| As it runs (1% band) | 34.8 | 2.31 | 16.9 | 26 | 46 | 28 | 17 | -3 | 92 | 18 | -1 | 13 | 15 | 96 | 15 | 18 | 31 | 223 | 32 |
| **To the edge** | **36.0** | **2.55** | 17.2 | 24 | 46 | 25 | 17 | 1 | 75 | 20 | 4 | 15 | 21 | 103 | 22 | 15 | 34 | 204 | 41 |
| Double costs, as it runs | 27.2 | 1.86 | 18.5 | 15 | 31 | 22 | 9 | -6 | 86 | 9 | 0 | 10 | 10 | 90 | 10 | 13 | 28 | 194 | 13 |
| **Double costs, to the edge** | **29.4** | **2.13** | 18.5 | 15 | 31 | 24 | 11 | -5 | 74 | 13 | 8 | 14 | 14 | 90 | 15 | 12 | 31 | 182 | 25 |

- **Gain at equal swings +4.4 points a year** (t 4.7, 13 of 16 years), at double costs +4.8 (t 4.7, 15 of 16).
- **Strict version:** if each January also had to choose between "to the target" and "to the edge", it took the edge in 2019 and from 2021 on: 34.4% a year, +0.13 Sharpe (t 2.4), double costs +0.23 (t 4.1). Count on something between the two.
- **Luck:** refusing resizing orders at random until the turnover is the same: -0.16 Sharpe (20 draws, best +0.03). A plain wider band, traded to the target: +0.04 to +0.10.
- **Other nets** (the lab's own): +0.18 (t 2.8), double costs +0.24 (t 3.8). **Other fills** (day average, Yahoo's open, close): +0.13 to +0.25. Rp 1 bn and Rp 5 bn: +0.24, +0.18. Half a tick instead of one: +0.16.
- 57% of days, 64% of weeks, 68% of months green, worst day -6.8%. 1,241 round trips, 41% won, mean +11.0%, median -2.2%. Without 2025 28.9%, without the two best years 24.6%.

## 2. Neural Three, averaged (MOONSHOT, a change to `idx_neural.py`)
| | a year | Sharpe | fall | double costs | fall | by year |
|---|---|---|---|---|---|---|
| Five weekdays, as it runs | 42.8 | 1.58 | 33 | 27.7 | 47 | 22 75 116 15 13 119 1 -17 45 -5 30 70 18 15 329 48 |
| **Averaged, set and band picked each January** | **41.7** | **1.82** | **25** | **34.2** | **34** | 30 50 69 27 6 96 13 -11 52 8 53 41 30 24 221 58 |

- At equal swings +8.4 a year (t 2.2, 11 of 16 years), double costs +13.7 (t 3.6). Picking one version each January instead: +0.11 Sharpe (t 0.9), double costs +0.42 (t 3.1).
- **On the other nets it is only +0.04 (t 0.4), double costs +0.23 (t 2.3).** It is insurance against high costs and a smaller fall, not a higher return. It holds more names and is a little closer to the new Vote Book (0.70 a day, before 0.64).
- The six versions around the live rule were chosen after seeing that averages work; the January choice between 6, 12 and 18 versions is the honest part.

## 3. Filing Drift: closing auction and TWM (WIN, a change to `filing_drift_fresh.py`)
One account, dead companies in, 2016 to 21 December 2026. The double-cost column keeps the versions chosen at normal costs; choosing again at double costs gives 19.7 to 20.9% as it runs. The blend of five versions is the portfolio's book; the live account trades the simple form.

| Blend, hedged | a year | Sharpe | fall | double costs | by year |
|---|---|---|---|---|---|
| As it runs | 25.7 | 2.43 | 8 | 18.0 | 29 26 29 11 4 3 29 33 42 49 35 |
| TWM for the IWM short | 26.3 | 2.48 | 8 | 18.6 | 29 26 29 11 4 3 29 35 44 51 36 |
| **TWM, a quarter of the half-spread still lost at the sale (claimed)** | **28.7** | **2.68** | 8 | **23.2** | 34 29 32 12 7 4 32 37 46 54 39 |
| TWM, 0.06% lost at the sale (as measured) | 29.2 | 2.72 | 8 | 24.1 | 35 30 33 12 7 4 32 38 46 54 39 |

- Live simple form: 23.6% as it runs, 26.2% claimed, 26.7% as measured; double costs 18.9, 23.5, 24.5%.
- **Why the auction is cheap:** 39,815 closing auctions of 1,058 small companies in 38 months of 2013 to 2026. The auction price is -0.000% from the last trade before it, typical gap 0.09%. In the thinnest group (under $50,000 in the last hour) -0.06% (t -3.5).
  For the book's own picks while it held them (1,993 days, 117 companies): +0.014%, against 0.73% charged now. Only 4 of these were days of a sale.
- **This part is a lower charge, not a better trade.** The data cannot show what our own order does to the price. The auction of the picks is worth $57,700 in the middle and under $5,900 on one day in ten: a $535 order (a $34,500 account) vanishes in it, a $5,000 order (the $100,000 paper account) is over a tenth of it on 46% of days.
- **TWM** uses its real daily value with payouts put back: +0.5 a year, better in 11 of 11 years at 1x and 2x. It needs no loan of shares. Futures save more (+0.7), but one micro contract is about $12,500 and the hedge of this account is far smaller. RWM +0.2 to 0.3.
- Buying at the first close instead of the open: -2.6 a year. The first day earns +1.8%.
- 742 picks on 438 days (simple form), 58% beat small companies after costs, mean +6.9%. 62% of days, 70% of weeks, 77% of months green, worst day -5.0%. Without the two best years 24.3%.

## What it does for the portfolio (round 22's planner, unchanged)
| Added at the same bad-case fall, planned points a year | steady | aggressive | double costs, steady | double costs, aggressive |
|---|---|---|---|---|
| 1 Vote Book to the edge | +0.1 | +0.3 | +0.4 | +0.3 |
| 2 Neural Three averaged | 0.0 | 0.0 | +0.8 | +0.7 |
| TWM only | 0.0 | +0.1 | +0.1 | 0.0 |
| 1 + 2 + TWM | **+0.3** | **+0.2** | **+1.1** | **+1.1** |
| 3 as claimed (alone) | +0.4 | +0.4 | +0.1 | +0.1 |
| All, auction as measured | **+0.8** | **+0.7** | **+1.4** | **+1.4** |

Tested 2022-26, all together, at equal swings: +2.4 and +2.0 a year (5% to 95%: +0.6 to +4.1, +0.2 to +3.7), double costs +4.1 and +3.5 (t 3.1 to 3.3). Under 0.5 planned points is inside the planner's noise.

## Dead
- **Netting the Vote Book and Neural Three in one account:** turnover 11.8 against 11.6. They seldom trade against each other.
- **The day's average instead of the open:** 34.0 against 34.8% (Vote), 41.9 against 42.8% (Three).
- **Avoiding wide ticks:** wide-tick stocks earn as much as the rest before costs. No entry over 0.8 or 1% tick: 0.00 to -0.04 Sharpe; a tick penalty in the ranking -0.17 to +0.10.
- **Fewer sales** (wait 3 to 20 days before selling an unwanted name): Vote -0.03 to -0.45. **Smoothed targets:** +0.01 to -0.19. **Bands that grow with a stock's cost:** no better than one band.
- **Jakarta's closing auction:** at half a tick +3.4 a year for Three averaged, nothing for the Vote Book. Books would have to pay under half a tick there; the closing price sits 0.3 ticks under the last trade before it (t -2.1).

## What could break it
- About 640 versions were tried. The books, voters and nets were designed on the same years in rounds 19 to 22. The changes save cost, which is mechanical; the returns themselves carry all the old doubt.
- One tick a side is a fair charge: the spread at the close is 1.65 ticks on average, one tick on 79% of days (14,586 wanted stock-days, 2021-26).
- TWM trades at a small gap to its daily value; I charge 0.05% a side.

## Wiring and data
1. `idx_vote_early.py`, `orders()`: for a held name still wanted, order to `want + band` when above and `want - band` when below, only when the gap is over the band. Band 0.025 in `config/round22/idx_vote_early.json` (January 2027 also picks 2.5%).
2. `idx_neural.py`: six slot books on the same ranking, start days 0 to 4 and 0 to 9, target = mean of their plans, one account, band 0.04 to the edge. January 2027 picks this set and band.
3. `filing_drift_fast.py` / `filing_drift_fresh.py`: sales as market-on-close at the official close, charge 0.05% plus a quarter of the seen half-spread; hedge = half as many dollars of TWM as invested, changed when 2% of the account off.
No new feed is needed for the IDX rules. TWM's price comes from Yahoo, its value from ProShares' daily file, which `crowd_clock.py` already reads.

## Files
`all.sh` runs everything in order. Engines `acc.c` + `ix.py` (equal to round 22's reviewer to 1e-6 a day), `usacct.c` + `usfd.py` (equal to his files before the one-account step). IDX: `prep_ix.py`, `decomp.py`, `t1.py`, `t2.py`, `n3.py`, `n3b.py`, `one.py`, `proof.py`, `nets2.py`, `n10.py`,
`idxauc.py`, `idxauc2.py`, `final.py`. US: `us1.py` to `us4.py`, `auc.py`, `fin2.py`, `ea.py`, `other.py`. Portfolio: `port.py`, `portfolio.csv`. Outputs in `data/*.txt`.
