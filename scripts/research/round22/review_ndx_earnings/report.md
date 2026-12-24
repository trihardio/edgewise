# Review of ndx_earnings: Echo Book (opening auction), 25 December 2026

**HOLDS at the fill the lab states (first trade of 09:30, 5 bps a side). Plan with about 10.5% a year, Sharpe 1.8, not 12.8%: nobody has measured the auction price for the names it trades, and the lab's proof for it does not count.**

## Rebuild (own code, written before the lab's was opened)
`base.py` panel, links, report events · `mins.py` raw minute bars · `links2.py`, `sig3.py` signals · `chain.py` own trees and yearly choice · `stress.py`, `fresh.py`, `half.py`, `last.py`, `auc.py` checks

| 2014 to February 2026, 1x | Lab | Mine |
|---|---|---|
| Rolling chain, a year / Sharpe / worst fall | 12.8% / 1.88 / 8.8% | **13.1% / 2.08 / 6.2%** |
| Active days, t | 932, 6.7 | 774, 7.4 |
| Green days / weeks / months | 58 / 62 / 73% | 59 / 64 / 70% |
| 2x costs | 5.1%, 0.82 | 7.2%, 1.23 |
| Order at 09:31, 20 bps a round trip | 2.9%, 0.49 | 4.5%, 0.84 |
| 75 months not looked at before | 10.3%, 1.70, t 5.0 | 11.1%, 1.88, t 5.6 |
| Without the best year | 11.2% | 11.5% |
| Shorts alone / longs alone | 9.3 / 3.0% | 9.1 / 3.9% |
| Fixed plain rule, bar 2.5, under $50m | Sharpe 2.02 | 12.8%, 2.20, fall 4.8% |

Mine by year: 2014 2.9, 2015 9.5, 2016 16.2, 2017 13.3, 2018 7.1, 2019 3.6, 2020 7.6, 2021 6.1, 2022 30.6, 2023 32.4, 2024 18.0, 2025 9.5, 2026 (two months) 5.8.

On the 3,833 trades both of us have, results agree (correlation 0.997, +56 bps before costs in both). Random sides: Sharpe -1.10, best of 300 -0.31. Correlation with QQQ 0.02.

**Why the two differ.** My yearly choice landed on other versions in 2014 to 2017 and 2019 to 2022 (trees in 2014, then plain bars of 1.5, 2.5 and 3 under $100m), so the daily correlation is 0.73. My trees have fewer facts than the lab's.

## Faults and gaps
1. **The proof for the auction price is biased.** The 302 stock-days ("auction 4.7 bps better for us") were picked by another lab's model because of their first print. In 78 of the 86 with a signal over 1.5 that model stood on the other side, so a first print that was too extreme counts in our favour. Where it stood on our side: +2.5 and +5.6 bps against us (8 and 6 cases). All 302 are Nasdaq names over $50m a day; since 2018 the book trades only names under $50m, half of them on the NYSE. For those, no auction price has been seen by anyone. LSE downloads were closed tonight, so I could not fetch them.
2. **What the first minute says** (own download, full bars, 10 random months, 866 trades with a signal over 2, before costs): first print +28 bps, average of the minute +23, end of the minute +18, worst price of the minute +1. Under $50m a day +30, +25, +21, +6. NYSE and Nasdaq names look alike. If the auction holds half of the first minute's move: **10.5% a year, Sharpe 1.78, worst fall 6.6%**, every year up; with 2x costs on top 4.7%, 0.86.
3. **A step is missing from the rule's text.** Before the links are measured, daily returns are cut at 20% and residuals at 3 sd. Without it the plain rule (2.5, under $50m) makes 9.8%, Sharpe 1.81, not 12.8%. Whoever wires it must copy this.
4. **The edge per trade has shrunk:** +88 bps before costs in 2022-23, +33 since 2024 (09:31: +20). More trades a day keep the return up (15.7% a year since 2024), but at 2x costs t is 1.4.
5. **Names that reported themselves in the last 20 sessions** are a third of the trades and make 1.7% a year alone (+23 bps against +67). Leaving them out gives 12.5%, Sharpe 2.21, fall 4.1%. Seen on the same years, so an idea to test, not a result.
6. **Dead companies.** A name needs a Yahoo price to be traded. Of $700m+ stock-days, 36% in 2014 and 26% in 2017 lack one, 1% now. The dead names that are in earn the same (+55 bps against +51), and 35 trades of names left out made +20 bps, so I see no flattering, but the early years cover fewer names than the text suggests.

## Checked and clean
- Bar labels are the start of the minute: the 16:00 bar equals the official close, the 09:30 open equals Yahoo's in 93% of trades. No price after 09:24 is in the signal.
- 99.99% of my leaders are in the lab's list, from my own reading of the filing times.
- The lab's filters on wild moves and bad opens remove nothing in my rebuild.
- No stale fills: 3% of first prints equal yesterday's close, and they earn +43 bps, less than the rest.
- Shorts since 2024: 92% are on IBKR's list today, nearly all of those with 10,000+ shares, 1% with a fee over 5%. Today's list, not that day's.
- No single name makes more than 2.1% of the profit. Without the ten best days 10.2%.
- Money in the first minute, names under $50m a day: middle $207,000, lowest tenth $52,000. A $10,000 order is 5% of the middle one.

## Not checked
- The real opening auction for names under $50m a day and for NYSE names. After 08:00: ticks of 09:30:00 to 09:31:00 for about 300 random trades of this book since 2022. It decides between 13% and 8%.
- LSE's live 09:24 prices against these bars. The lab's own trees (2014 to 2017): read, not rerun.

Files: `returns_echo_rebuild.csv` (first print), `returns_echo_rebuild_half_minute.csv` (the careful number).
