# us_arb: two prices for one thing (round 20, 23 December 2026)

**Discount Snapback's worst fall drops from 51% to 22%, at nearly the same return.** The cure was three things: smaller size when funds swing,
calmer funds when credit is weak, and double money only from mid-December to early February, when tax sellers of closed-end funds are gone.
Every other pair of prices in the mission lost to costs. 1,444 versions tried, all in `trials.csv`.

| 2006 to 22 Dec 2026, after costs, rolling yearly choice | % a year | Sharpe | Worst fall | 2016 on | 2023 on |
|---|---|---|---|---|---|
| **Winter Shield** (2x in the window, never otherwise) | **22.8** | **1.70** | **22%** | 21.0 | 23.6 |
| **Snapback Shield** (never borrows) | **16.7** | **1.54** | **21%** | 16.4 | 18.3 |
| Round 19 Discount Snapback, as reviewed | 26.7 | 1.11 | 51% | 22.9 | 19.5 |
| Winter window fully invested, no borrowing (fixed window) | 18.5 | 1.57 | 22% | 16.5 | 18.4 |
| SPY sized to Winter's volatility | 7.9 | 0.67 | 39% | | |

Winter by year: 06 +42, 07 +15, 08 -2, 09 +35, 10 +6, 11 +10, 12 +51, 13 +43, 14 +41, 15 +20, 16 +21, 17 +21, 18 +10, 19 +33, 20 +11, 21 +54, 22 -5, 23 +27, 24 +26, 25 +11, 26 +31.
Shield by year: 06 +33, 07 +11, 08 -4, 09 +32, 10 +8, 11 +5, 12 +32, 13 +26, 14 +28, 15 +9, 16 +19, 17 +13, 18 +4, 19 +23, 20 +9, 21 +38, 22 +6, 23 +19, 24 +25, 25 +7, 26 +22.

## The rule
1. **Funds and forecast:** round 19's US closed-end funds with a daily net asset value, and its walk-forward forecasts, refitted each January. Score = mean of three forecasts, each divided by its own spread: the four-model mix, the 5-day ridge, and the
   plain gap (60-day mean discount less today's, less a fifth of today's, halved). Less 1% x (fund beta - 1) x the share of five warnings that are on.
2. **Warnings, all known the evening before:** SPY under its 200-day mean; the average fund under its 100-day and under its 50-day mean; HYG under its 50-day mean; fund volatility in the top fifth of two years.
3. **Book:** ten slots, equal again each quarter. Swap when the gain in score is over twice the trading cost of both funds. Exact code: `rebal.py`, `tilt.py`, `shield.py`. Signal of one close, trade at the next.
4. **Size:** 20% yearly volatility divided by the book's own recent volatility, never over 100%. The rest is in Treasury bills.
5. **Winter:** double that size from 15 December to 15 February (window picked each January on earlier years; this is the pick for 2027). Borrowing costs bills + 1.5%, and 0.25% a side on the added money.
The yearly choice picks forecast, beta tilt, warnings, 10 or 20 funds and volatility target by past Sharpe, and the window by past growth.

## Why the winter part is not luck
- Let past years pick any 46-day stretch: 16 December comes out every year since 2012, and every year since 2006 when the average fund's history from 1999 decides. That blind version makes 21.2% to 21.8%.
- The Shield rose in 22 of 25 winters (+5.0%, t 6.8). Over SPY, TLT and HYG the window adds 2.4% a month (t 5.5).
- Other tax years, other months: Sydney funds around 30 June +3.7% (13 of 13 years up), London around 5 April +3.9%, US preferreds around 31 December +2.9%. At other times the same names make 0.5% to 1.3%.
- Funds that later closed rise too: +2.0% (13 of 16 winters), price only.

## Luck and stress
| Test | Winter | Shield |
|---|---|---|
| 2x costs | 18.7%, Sharpe 1.39 | 13.9%, 1.29 |
| One more day late | 16.2%, 1.33 | 11.5%, 1.15 |
| Without 2021, the best year | 21.4%, 1.61 | 15.8%, 1.46 |
| Random funds, same rules | 7.7%, best of 20: 10.0% | 5.0%, best 6.9% |
| Average fund, same rules | 9.6%, 0.87 | 7.0% |

More money: 1.5x all year (3x in winter) 33.4% with a 32% fall; 2x (4x in winter) 44.4%, 41% fall and a 4.6% chance of losing half within five years. Leverage is not an edge.

## What could break it
- **Same bet as Discount Snapback** (daily correlation 0.75 for the Shield, 0.70 for Winter). It should replace that book, not sit beside it.
- Funds that closed before 2011 are missing: take about 2 points a year off. Tax on dividends takes another 1 to 1.5.
- Real spreads decide a lot: funds held trade about $1.5m a day. A 1% extra round trip would eat most of the gain of a 7-day trade.
- The winter gain rests on 21 winters, and three of the last five were small (22 -2%, 25 -3%, 24 +4% at 2x). A broker may lend less on small funds.

## Fault found
The slot book, round 19's version included, never evened out its slots: one fund had reached 33% of the money in December 2026, 39% at most. The paper Discount Snapback book sizes a new fund by what was sold, so it will drift the same way.

## Dead, with the number
Announced mergers 4.4% a year of time held. SPACs near trust 1.2% to 3.7%. SPAC warrants: the median loses 10% to 35% in half a year. Crypto trusts +1.5% at best. Twin share classes 2.8% at best. Foreign holding companies -1.7%. Foreign shares against home -0.1% since 2016. Preferreds 2.4%.
Bond ETFs against fund value 1.5%. US lenders against published value -4.1%. Tender expiry short 5.3%, -1.8% at real borrow. Rights-sale short 1.9%, 0% at 20% borrow. London and Sydney funds without net asset values: no better than random names. Odd lots: about $79 an offer, 15 offers a year; the filings with final prices refuse our reader.

## Tier and daily source
**WIN, both.** Free source: the feeds of the live `us-discount-snapback` paper book (Yahoo prices and net asset values each evening), plus SPY, HYG and BIL. Nothing new to pay for.
The window is open now: on the 21 December close the ten funds were BGR, BRW, CLM, KYN, NAC, NML, NMZ, OIA, PEO and TYG, at 95% size before doubling.

Rebuild: `.venv/bin/python scripts/heavy.py sh scripts/research/round20/us_arb/run_all.sh`. Returns: `returns_winter_shield.csv`, `returns_snapback_shield.csv`.
