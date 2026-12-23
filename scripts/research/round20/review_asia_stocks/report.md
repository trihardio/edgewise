# Review of lab asia_stocks: the two Taiwan monthly-sales books

Both claims hold. My rebuild earns a little more than the lab says, so nothing had to be repaired. Plan on less than the backtest:
about 15-18% a year on the main board. The books are long only and fell 62% and 43% at their worst.

| Book | Lab: return, Sharpe, worst fall | My rebuild | 2x costs, same choices | Without best year | Verdict |
|---|---|---|---|---|---|
| tw_sales_main, 2007-2026 | 22.2%, 0.92, 61% | 25.6%, 1.05, 62% | 17.9% | 21.5% (2009) | HOLDS |
| tw_sales_tpex, 2015-2026 | 25.7%, 0.91, 46% | 28.2%, 1.00, 43% | 21.7% | 25.0% (2020) | HOLDS (moonshot) |

By calendar year, my rebuild:
- Main: 2007:44 2008:-44 2009:146 2010:24 2011:-28 2012:12 2013:73 2014:31 2015:7 2016:43 2017:24 2018:3 2019:21 2020:41 2021:50 2022:-12 2023:110 2024:70 2025:14 2026:15
- TPEx: 2015:12 2016:20 2017:54 2018:-3 2019:46 2020:71 2021:68 2022:-13 2023:61 2024:26 2025:23 2026:7

I wrote the rebuild (`core.py`) from the written rule and the raw exchange and sales files before opening the lab's code. Daily returns
correlate 0.96 and 0.97 with the lab's. For December 2026 my list has 19 of the lab's 20 main-board names and 38 of its 40 TPEx names.

## Why my number is higher (main board, `gap.py`)
Mine starts at 26.2%. Each line adds one of the lab's habits to the one before.

| Lab habit | Chain |
|---|---|
| Next name bought when one opens limit-up (mine leaves cash) | 23.4% |
| Facts allowed with 8 or 12 months of history (mine wants all) | 27.4% |
| Six-month price change on raw prices, dividends and capital cuts not repaired | 22.9% |
| A stock halted on the fill day booked as gone at -30%, though it comes back | 21.1% |

The last two are small faults in the lab's code, and both cost it return. Details this small move the result by 4-6 points a year,
because the chain mostly holds 10 names. The 27 fixed versions run from 12% to 28%.

## What I attacked
1. **Dead companies: harmless.** The sales pages leave out companies that later left the board: 9% of liquid names in 2013, near 0 now. The
   lab filled them with random scores. I fetched real sales for 214 of the 228 from FinMind (free, no login; it matches MOPS exactly where both
   exist). Main goes from 26.2% to 25.7%, TPEx from 26.9% to 28.3%. These numbers are in the table above.
2. **Prices: sound.** Held positions differ from Yahoo's adjusted prices by over 5% in 4 of about 2,300 position months since 2007 on the main board and
   2 of about 1,700 on TPEx. Dividends of summer 2005 are missing. That only touches the years before the chain starts.
3. **Fills: fine.** At the whole day's average price instead of the open: 24.7% and 26.8% (from 26.2% and 26.9%). Half a percent worse on every
   fill: 17.2% and 21.1%.
4. **Later corrections: small.** 1-5% of figures differ from the "same month last year" column a year later, under 1% by more than 5% (2012 aside,
   when the accounting rules changed). I found no more archived original pages than the one the lab used.
5. **Facts chosen after seeing 2012-2026: this flatters the main board.** I let every January pick its facts, as well as the version, from
   all 16 the lab had, on earlier months only. Main falls to 15.1% (best four facts) or 18.2% (best six). TPEx stays at 27.7-27.8%. The lab fixed
   its facts before it saw 2004-2011 or TPEx: over 2007-2011 my main book made 12.2% a year.
6. **Market exposure: part of it.** 100 random books with the same turnover: best 6.8% (main) and 12.0% (TPEx) against 25.3% and 32.6% for the
   20-name version. But the lab compared itself with TAIEX without dividends. With them, 0050 at the same swings made 24.9% from
   2015, and the lab's main book 24.8%: a tie. The lab's TPEx book made 26.5% against 28.5%. Over 2007-2026 the lab's main book is clearly
   ahead: 22.5% against 16.7% (dividends taken as 3.7% a year). My versions since 2015: 29.1% against 24.7%, and 28.9% against 27.7%.
7. **Bigger stocks earn less.** Trading over TWD 200m a day: main 15.3% with a 74% fall, TPEx 23.5%.
8. **A few trades.** The best 1% of position months bring 25-31% of the gains. Without the six best months: 20.0% and 16.7%.
9. **The 200-day brake works on the main board:** 22.3% a year, Sharpe 1.11, fall 30% (lab 19.1%, 0.95, 31%). It was looked at after the
   result, as the lab says. On TPEx it does not help (19.8%, fall 43%).

## To fix before it goes on paper
- **Late filers.** From January 2026 insurers and groups that own one may publish sales until the 15th (Economic Daily News,
  money.udn.com/money/story/5607/9162636). The rule reads them on the 11th. Leave those names out; it costs the main board about 2 points in 2026.
  Once, in February 2020, the deadline moved to the 15th for everyone. That month does not matter for the result.
- **Small accounts.** A search result for Interactive Brokers' fee page shows 0.08% with a minimum of TWD 80 an order (I did not read the page).
  Below TWD 100,000 an order the minimum bites. Main, 20 names: 19.1% on TWD 300,000, 24.2% on 1m, 25.3% on 3m. TPEx, 40 names: 12.8%, 23.4%, 26.6%.
- **Same bet twice.** The two books move together (lab 0.78 daily). Give them one risk budget.

## Not checked
Stocks under trading restrictions (special call auctions, cash in advance), odd lots on TPEx, whether an Indonesian resident can really open
both boards, the 21% dividend tax for a private person, and original sales pages beyond the one the lab compared.

Versions I ran on each board: the lab's 27, plus 18 yearly choices in point 5. None was picked to improve the result.

Files: `core.py` rebuild, `gap.py` differences, `dead.py` and `fm.sh` dead names, `stress.py`, `bench.py`, `hind.py`, `hind2.py`, `vw.py`, `late.py`, `last.py`
attacks, `final.py` writes `returns_tw_sales_main_corrected.csv` and `returns_tw_sales_tpex_corrected.csv`.
