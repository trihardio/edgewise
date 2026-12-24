# Review of lab ndx_rotation: Strongest Few (round 22, 24 December 2026)

**Verdict: HOLDS, as a MOONSHOT and no more.** My own rebuild gives 39.4% a year against the claimed 36.6%, with a daily correlation of 0.99. One real data fault costs 0.3 points.
The rule did earn this. Whether it will again is open: three stocks and three quarters made the whole lead over QQQ.

The folder was empty when I began, so nothing here comes from the two earlier attempts.

## What I rebuilt, and from what
- Members: Wikipedia's change table walked back from today's list. It agrees with the press-release list at nine December dates, apart from renamed tickers (and Xilinx, which the press-release list lacks in 2018).
- Prices: my own Yahoo download (203 tickers). Dead companies come from the SEC fails-to-deliver file, splits set by hand. Over 99% of member days have a price in every year (missing days carry the last price, ten at most).
- Engine: written from the text of the claim before I opened the lab's code. Orders fill at the next close, 0.05% a side, every start day averaged.

| 2 January 2014 to December 2026 | A year | Sharpe over bills | Worst fall |
|---|---|---|---|
| Lab's claim (its code gives its csv exactly) | 36.6% | 1.03 | 40% |
| **Lab's claim with the fault repaired** (`returns_strongest_few_corrected.csv`) | **36.3%** | **1.02** | **40%** |
| **My rebuild from the description** (`returns_mine.csv`) | **39.4%** | **1.04** | **44%** |
| My simple form (3 names, keep to 9th, weekly fifths) | 39.5% (lab 40.2%) | | 43% (lab 43%) |
| QQQ with dividends | 18.0% | | 35% |
| QQQ at the same swings, borrowing at bills + 0.5% | 26.7% | | |

| Year % | 14 | 15 | 16 | 17 | 18 | 19 | 20 | 21 | 22 | 23 | 24 | 25 | 26 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| My rebuild | 25 | 24 | 45 | 51 | 5 | 30 | 179 | 18 | -22 | 55 | 17 | 73 | 101 |
| Lab, repaired | 31 | 20 | 43 | 45 | 6 | 26 | 143 | 18 | -21 | 54 | 8 | 60 | 110 |

## Faults
1. **SPCX is two securities in the lab's price table.** An older fund with that ticker (22.20 dollars) is glued in front of SpaceX (135 dollars on 12 June 2026). The jump ranked SpaceX as strong, and the book bought it on 16 July, 34 days after its listing, with 14% of the money.
   Without it 2026 is 110.1% instead of 115.3%, and the whole record 36.3% instead of 36.6%. No other re-used ticker was traded. **The app needs a guard: no ranking before 126 sessions of the same company.**
2. **The description is not the code.** The "12-month versions" are four measures (12-month return without the last month, the same over its swings, the unexplained move, the return against its industry). "All" is eight measures, not six. With the lab's measures (all but the industry one) my engine gives 34.0%, with the six of the text 39.4%. The claim sits between.
3. Books that act every 21 or 63 sessions use six start days, not all. Mine use all; no harm found.
4. Alphabet always, and Broadcom from 2018, have no market value in the lab's table and get the median member's. Repairing it moves the result by half a point. Monster's value is twice too high in places. Neither flatters.

## Attempts to break it
- **Future data:** members, ranks, yearly choice and fills use only earlier days. My first run used market values with later splits in them and showed 45.5%: that error was mine, and the lab does not have it.
- **Costs and fills (simple form):** 2x costs 38.8%, next open 39.3%, one session later 38.9%, ten sessions late 37.7%. A 30% tax on dividends costs about 0.2 points a year. Turnover is about 11 times the account a year counted both ways, before netting.
- **Luck:** strength histories swapped among companies of like swings, 20 times: 16.7% on average, best 24.0%. Swapped among all, 20 times: 12.8%, best 21.6%. The most jumpy names without any strength rule: 17.6%, fall 70%. So it is not only a bet on wild stocks.
- **Leverage or market:** beta 1.31. Alpha over QQQ 15.7 points a year, t 2.6 (lab 14.3, t 2.4). That is weak after about 5,555 versions. The average of all 522 versions has alpha 4.7, t 1.1.
- **Names:** without Nvidia 26.9%, Tesla 30.6%, Micron 35.1%; without all three 17.6%, alpha -0.2 (lab 18.0%). The index itself loses only 1.4 points without them.
- **Periods:** 2021 to 2025 23.4% a year, alpha 7.4, t 0.8. Without 2020 31.5%; without 2020 and 2026 26.5% (QQQ 16.2%). Take the best 3 of 52 quarters out of the repaired claim and its lead over QQQ at equal swings is gone.
- **Three names is the whole point:** chosen among versions with five or more names 30.1%, t 1.75; ten names 21.1%, t 0.5. The lab saw this on the full history before it built the grid, so the choice of three is only partly out of sample. A choice on the last three years alone gives 25.6%, about QQQ at equal swings.

## For a paper account
- Expect falls of 40 to 45%. The worst month, -28.6%, was July 2026. Size it so that this does not hurt.
- On 21 December my list was MRNA 34, REGN 29, ROP 13, ADP 7, AMGN 4, WDAY 4. The lab's was MRNA 36, REGN 31, PANW 12, ADP 10, ROP 7, WDAY 5. The two big places agree; small ones depend on the start day and on tiny price differences.
- Closest book: Leveraged Engine A, 0.67 daily. Treat it as partly the same Nasdaq bet.

## Not checked
The stops, the 25% limit on one name, the 400 companies outside the index, 2007 to 2010, the win rate per stay (53%), the alpha over the momentum factor, and the table of picks.

## Files
`members.py fetch.py diag.py ftd.py ftd2.py panel.py engine.py main.py compare.py tests.py extra.py gap.py labdrop.py today.py`; run `j1.sh`, then `j4.sh`. Outputs are in `data/*.txt`.
