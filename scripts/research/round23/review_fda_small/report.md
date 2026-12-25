# Review of fda_small: Drug News Short (25 December 2026)

**Verdict: WEAKER.** The arithmetic is right and the opening price was there. But the 8.2% is the best filter of the ones the lab looked at, applied to the years that chose it. Chosen each January from earlier years only, the book makes **6.0% a year, Sharpe 0.81, worst fall 16% (2014-26), and 0.8% at double costs.** Small paper account, not a WIN.

## The rebuild (own code from the raw panel, 8-K clock and search hits, written before opening the lab's book code)
| | a year | Sharpe | fall | 2x costs and borrow |
|---|---|---|---|---|
| Lab's file, 2012-26 | 8.2 | 1.12 | 15 | 3.8 |
| Mine, same rule, same years, one account | 7.9 | 1.04 | 16 | 2.5 |
| Mine, 2014-26 | 9.1 | 1.14 | 16 | 3.3 |
| **Part A's filter chosen each January from earlier years, plus part B, 2014-26** | **6.0** | **0.81** | **16** | **0.8** |

Daily correlation of lab and rebuild 0.96. By year, corrected: 2014 -1, 15 -3, 16 3, 17 8, 18 8, 19 3, 20 7, 21 22, 22 8, 23 3, 24 17, 25 -4, 26 9. Without the best year 4.8%. t 2.9.

Reasons for the gap between lab and rebuild:
- Half-spread: I charge at least the median of the company's size group (0.92% on average), the lab charges the measured one, which is zero for a quarter of the names (0.53%). This explains most of the difference at double costs.
- The lab adds the returns of 12 (part A) and 3 (part B) separate simulators. In one account the result is almost the same, so that trap did not bite.
- The lab also counts filings accepted during the session before. The claim says "since the last close". Few cases.

## What is wrong with the claim
1. **"Rolling" is not rolling.** Part A's filter (items 8.01 or 7.01, without 2.02, 1.01, 3.02, $20m to 2bn) was found on all years. Of 20 filters (5 item sets by 4 size bands) it ranks **first**: 5.6% a year against 3.1% for their average. Any 8-K 3.9%, earnings mornings -1.3%. The yearly pick gives 2.6% for part A. The lab says itself that it expects 4 to 5%.
2. **Costs eat it.** Part A alone makes 0.7% a year at double costs.
3. **The money is in names the model calls expensive to borrow.** Half of the trades (model fee under 10%) earn +1.0% each (t 1.1), 1.5% a year. Fee 25 to 50%: +7.7% each. $300m to 2bn: +0.9% each (t 1.1). $100m to 300m: +6.6% (t 5.4). If those shares cannot be borrowed on the morning itself, little is left. Nobody has a list from such a morning.

## What held
- **Opening price.** LSE Data minutes of 486 trades since 2017 (lab: 76), run through the same simulator, net result a trade: Yahoo's opening 3.05%, first minute's average 3.17%, five minutes 2.84%, fifteen 2.53%, thirty 2.37%. Whole book from the five-minute average: 6.9% against 7.5% (2011-26). 119 of these series are on another split basis and were scaled to the opening, so for them only the later minutes are a test. From the first close: 1.1% a year. 147 of 730 mornings asked are missing at LSE, mostly dead names.
- **Decision before the bell.** The last pre-market price before 9:25 already shows 10% lower in 367 of 391 cases of part A.
- **Clock.** 8-K times lie between 6:00 and 22:00 New York in every year. Only filings accepted before 9:00: 7.6%; before 8:00: 6.5%.
- **Prices.** 720 of 720 Yahoo gaps found again in the raw file; 3 cases were dropped by the panel's cleaning. 11 of 455 comparable prices differ by over 40% from the SEC's prints (mostly splits in the same week); without them 7.3%.
- **Borrow today.** 119 of 129 trades of the last two years are on IBKR's list of 23 December, fee 0.6% at the median, 3.7% on average (model 7.0%). It is a list from after the event. Fee times three: 5.2% a year.
- **Luck.** 15 books of random quiet 8-K mornings: -3.0% a year on average, best -0.8%.
- **Few trades?** Without the ten best 6.0% (2011-26). No position ended by a delisting inside its hold.
- **Part B** before November 2019: +2.5% a trade (t 1.8, 99 trades), since then +6.4% (t 4.1). Half as strong when unseen, as the lab says.

## What it adds
Half size on round 22's plans as tested, 2022 to November 2026: aggressive 61.1 to 66.6% a year, fall 9.6 to 8.0%; steady 44.3 to 49.2%, 7.8 to 7.0%. Sharpe does not rise (4.06 to 4.05, 4.14 to 4.01). At double costs of the short about +0.5 points. 2025 cost the plans 4 points. Weekly correlation 0.01 and -0.02. The book's own t on these years is 1.6. Not tested against the six books at the same bad-case fall.

## If it goes on paper
- Start at half size and record the borrow fee and shares available at 9:25 on every signal, traded or not. That is the open question.
- Fill at the average of the first five minutes, not at Yahoo's opening.
- The keep and drop marks are weak: 30 positions with a spread of 20% have an error of 3.6 points, so +1% and -2% are mostly chance. Use 31 December 2027 (about 70 positions) as the real decision, and the 12% fall as the stop.

## Not checked
SIC codes as they were on each date; openings before 2017 against a second source; borrow on the event morning.

Code: `core.py` (data), `sim.py` (account), `a1.py`, `a2.py`, `b1.py` (events, parts), `c1.py` (against the lab), `d1.py`, `e1.py`, `v1.py` (cuts, raw checks), `m1.py`, `m2.py` (minutes), `roll.py`, `roll2.py` (yearly pick), `o1.py`, `o2.py` (plans); run each with `run.sh`. Returns: `returns_drug_news_short_corrected.csv`, `returns_drug_news_short_rebuilt.csv`.
