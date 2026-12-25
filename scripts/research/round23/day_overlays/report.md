# Lab day_overlays (round 23, 25 December 2026)

## Verdict
**One more day book fits on the free margin, but it is a moonshot, not a second day half.** Opening Auction Pairs looked like +5.8 planned points a year until I put the companies back that have left the exchange. Rebuilt on all US names, with 4% of the US money at most in one name, it plans +3.6 points at normal costs and about 0 at double costs. The tested gain is +0.4 (steady) to +1.5 (aggressive), inside the noise.
1. **Day Picks, all US names, on free margin:** MOONSHOT. Alone 9.2% a year, Sharpe 1.04, fall -13%, 3.9% at double costs.
2. **Fix Clock at three times the US money, inside the US broker account:** MOONSHOT. +2.3 / +2.6 / +2.0 planned points (steady, aggressive, moonshot), tested gain +2.0 to +2.5 (t 2.2 to 2.7). At double costs it takes 1.4 to 1.7 away.
3. **Keep 8% of the US money free of margin.** The day half's size rule fills the account to the last cent. With real daily losses that is short of margin on 6 of 1,297 days (steady, aggressive) and 158 (moonshot). With 8% free: none. It earns nothing and costs 0.0 / 0.0 / 0.4 points.

Both books together: +7.1 planned (steady 22.2%, bad-case fall 16.0%; aggressive 28.2%, 25.6%), -1.7 and -1.3 at double costs.

## The fault that decides this lab
**Round 22's Opening Auction Pairs, its review and my first numbers use today's Nasdaq list.** 297 companies that vanished since are missing, 16% of all picks. One of them, UGRO, was a pick to sell short on 25 March 2026 at 8.08 and closed at 36.29, on 78 million shares.

| Same models and draws, 2015-26 | A year | Sharpe | At 2x costs | Worst day |
|---|---|---|---|---|
| Round 22's form, today's list (gives the review's file again: 24.6%, 1.29) | 25.6% | 1.44 | 0.47 | -7.7% |
| the same with vanished names | 21.9% | 1.21 | 0.30 | **-35.6%** |
| My cheaper form, today's list | 17.4% | 1.40 | 1.03 | -8.7% |
| the same with vanished names | 10.2% | 0.70 | 0.45 | **-42%** |
| and at most 4% of the money a name, shorts bought back at +50% (filled at +87.5%) | 6.0% | 0.83 | 0.40 | about -6% |
| **the same with today's NYSE names added (claimed)** | **9.1%** | **1.02** | **0.46** | **-5.8%** |

Round 22 had written that the list "does not flatter it". For the way the book was traded, it does.

## Day Picks, all US names (claimed)
**Rule.** Round 22's review models (`day2`) rank all US stocks of $5+ and $50m+ a day on the 09:27 price. 120 versions: both sides, shorts or longs; 3, 5, 7 or 10 names a side; the model must expect 0, 20, 40, 60 or 90 bps at the limit price; $50m or $200m a day. Each January the 20 with the best Sharpe at 1.5x costs on all earlier years share one account.
Nasdaq names (vanished ones with them) and NYSE names choose apart. An order goes out only from 2.7% of the US money ($1,000 of $37,000) and is cut at 4%. Limit-on-open, SPY for the difference, out in the closing auction. A short is bought back when it is 50% up.
Size each morning: (1 - margin used - 8%) / 40%, at most 1x. The day half gets what is left from 10:00.

By year, 2015 to 2026, draw 0 (nearest the mean of five draws of the 09:27 miss): 9, 3, 2, 7, 2, 14, 12, 14, 4, 24, 27, -4%. Without 2025 7.7%, Sharpe 0.92. t 3.6, 2,838 days, 11,347 picks, 55% won. Green: 56% of days, 62% of weeks, 67% of months.

| Added, five draws | Steady | Aggressive |
|---|---|---|
| Planned, 1x costs | +2.6 +5.2 +2.3 +3.6 +4.3 (mean 3.6) | +2.8 +4.9 +2.5 +3.7 +4.1 (mean 3.6) |
| Planned, 2x costs | -1.0 to +0.5 | -0.7 to +0.7 |
| Tested gain at equal swings | -0.4 to +1.2 (t under 0.8) | +0.6 to +2.2 (t under 1.5) |

- **Luck:** 0 of 500 books of random names (same day, same ATR or gap tenth) did as well: 0.7 to 1.0 bp a day gross, at most 2.1, against 6.3.
- **Real auctions**, 150 days, only for the Nasdaq form on today's list: +16.6 bp a day net, t 2.5, +5.6 without the best five days. The opening auctions of the NYSE were never measured; I charge them the Nasdaq loss.
- **Against it:** -2.0% in the last 250 sessions. The longs earn nothing since 2022. The best 20 days make half of it (Sharpe 0.60 without them). The 4% cap was chosen after I saw UGRO. A shorted stock that goes up fivefold through a halt costs 16% of the US money, 6% of the account. NYSE names are today's list. Whether each short could be borrowed is unknown (GME on 26 January 2021 is among them).
- The night twin made Sharpe 1.45, but 0.91 since 2022 and -7.7% in the last 250 sessions: not claimed.

## Day half's rule on other funds: dead
Nine funds never read before, 2023 or 2024 to 24 December 2026, net a year: IWM -2.9, TLT -2.8, USO -11.6, XLF -7.1, XLE -7.0, EEM -3.7, SLV -6.9, HYG -5.9, FXI -11.2%. None above zero, so an average over funds has nothing to average. My half-hour version gives QQQ Sharpe 2.03 and SPY 1.96, so the coarse bars are not the reason. The rule belongs to the Nasdaq and the S&P.
Not tested: 2020-22 for these funds (see "My mistake").

## Fix Clock at 3x
**Rule.** Fix Clock exactly as its review coded it (`../review_wildcard/`), order size 3 x the US money, in the currency part of the same broker account. It trades from 08:00 to 15:00 Tokyo, the New York evening, when the day half is flat.

| 2009 to 11 Dec 2026, on the US money | A year | Sharpe | Worst fall |
|---|---|---|---|
| 1x, as reviewed | 2.1% | 1.23 | -4.7% |
| **3x, 0.5 bp a trading day dearer** (small orders pay the broker's minimum) | **4.75%** | **0.95** | -14.3% |
| 3x at double costs | -1.8% | -0.34 | -39% |

By year from 2009: 3, 7, -3, -4, 4, 1, -4, 14, 10, -1, 6, 12, -1, 8, 10, 7, 6, 10%. Without 2016 4.2%. 1,731 days, 55% won, 64% of months green, worst day -7.9% of the US money (31 October 2011).
- Correlation with the US books 0.02 or less. At 1x it adds 1.1, at 5x 4.4, but I would not go past 3x.
- With half the edge +0.5 / +0.9 / +0.8.
- Room for it at 5% currency margin and 8% kept free: 100% of evenings (steady, aggressive), 91.5% (moonshot).
- **Assumed, not checked:** the currency margin rate, the broker's smallest commission, and that one account may hold both.

## Is a morning reading of the margin safe?
Not without a cushion. I did not have minute prices of the small companies. I took a bound instead: the desk's and Engine A's loss of the day, and the day half 1.5% against us at full size, all at the same moment.

| Kept free | Steady, aggressive: days short | Moonshot: days short | Day half's mean size |
|---|---|---|---|
| 0% (portfolio lab's rule) | 16 of 1,297 | 292 | 0.999 / 0.956 |
| 4% | 0 | 2 | 0.997 / 0.926 |
| **8%** | **0** | **0** | 0.992 / 0.886 |

The bound uses closing losses of the small companies, so a deeper dip inside the day is not in it. That is why I take 8% and not 4%. A day half of 1.5x or 2x adds only 0.0 to 0.9 points: leave it at 1x.

## Sameness
Day Picks: 0.53 daily to round 22's corrected Opening Auction Pairs, the same idea in a cheaper form. Fix Clock at 3x is Fix Clock.

## My mistake
**This lab used up the shared LSE allowance.** My share was 500,000 rows. LSE charges the one-minute rows it reads, not the half-hour rows it returns, and my stop counted the wrong ones: roughly 4 million (estimate). 12.40 of 12.5 million were gone at 09:57, until 08:00 on 26 December. The lead was told at once.

## Files
`final.py`, `o6.py`, `o7.py`, `chk3.py` (overlays, honest), `dead.py`, `dead2.py`, `cap.py`, `old.py` (vanished names), `funds.py`, `o3.py`, `fix.py` (Fix Clock), `half.py`, `worst.py`, `big.py` (margin). Run through `run.sh <name>`. About 515 versions in `trials.csv`.
