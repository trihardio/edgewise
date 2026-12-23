# Review of lab statarb, round 20 (2026-12-23)

Two claims. Crash Net holds. Weekend Snapback is real in sign but weaker than stated.

| Claim | Lab | My rebuild | Verdict |
|---|---|---|---|
| Crash Net, 2021 to November 2026, a year | 17.2%, Sharpe 1.60, worst fall 10.0% | 18.6%, Sharpe 1.77, worst fall 5.7% at midnight marks, **48% inside the day** | HOLDS |
| Weekend Snapback, July to 21 December 2026, total | 40.7%, Sharpe 2.35, worst fall 14.6% | 24.3% at the lab's cost; **21.4%**, Sharpe 1.95, worst fall 13.1% at measured cost | WEAKER |

The rebuild was written by the earlier reviewer from the rule text and raw bars. I reran it, recomputed 40 random crash trades from the raw hourly
and 15-minute files (all equal), and only then read the lab's code.

## Crash Net
| Version | a year | Sharpe | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 to Nov |
|---|---|---|---|---|---|---|---|---|
| Lab file | 17.2 | 1.60 | 47 | 9 | 10 | 37 | 2 | 3 |
| Mine, my own yearly choice | 18.6 | 1.77 | 49 | 10 | 10 | 38 | 9 | 1 |
| Mine, the lab's choices | 18.7 | 1.56 | 51 | 9 | 6 | 50 | -3 | 9 |
| Average of all 384, no choice | 25.3 | 2.40 | 71 | 8 | 18 | 51 | 8 | 6 |

**What explains the gaps.** The lab lets memecoins take up ranks (about 9 of the top 40 in 2024-25) but does not trade them, and still divides by 40.
With that convention my numbers are 17.7% and correlate 0.99 with its file. The rest: the lab holds one bar longer and spreads funding evenly.
My yearly choice differs because the best versions are nearly tied; the lab's picks rank 13th to 172nd of 384 in my table. The choice adds nothing.

**Tests it passed**
- 2x costs: 17.3%. Orders priced one bar late: 19.9%. Without 19 May 2021 (17 points in one day): 15.4%. Without 2021: 13.2%. Memecoins kept in: 19.4%.
- Same trades moved to random days within a month: loses money in all 300 draws. BTC at the same volatility: 4.6% a year. BTC beta -0.03.
- Crash clusters with 10 or more coins: 68, of which 84% won, t 4.4. The price file holds 308 coins that stopped trading before November 2026.
- **Fresh December, 1-21, on 15-minute bars: +0.6% to +2.0%** in five versions, while BTC fell 24%. The lab read -0.4% on hourly bars with
  no 0.8 target. It is one crash day (4 December). 23 of the 44 coins carry no funding in this test.
- Closest round 19 book: Cascade Rebound, 0.14 daily.

**What is worse than the lab says**
- **10 October 2025: the account was down 48% (my choices) to 56% (the lab's choices) from its peak at the bar lows, not 34%.** I get the lab's
  34% from its own event file: it held 26 coins with 65% of the money, apparently because coins it never trades filled about 14 of its 40 ranks. The rule as written
  holds 40 coins with all of it. The mark adds every coin's low in the same 15 minutes, so it is the worst case. At 2x that is
  96% to 111%, a wiped-out account, not a 68% fall. Use 1x at most.
- The edge is fading: 5.2% a year over 2025-26 with my choices, 2.8% with the lab's. That is about cash.
- It depends on the fill. Orders must trade 1% through: 12.3%. 2% through: 8.7%, and 2022, 2023 and 2026 lose or make nothing. Market exits 1%
  worse: 12.1%. Without the best 20 days: 4.9%.
- Not checked: whether Binance accepted and refreshed orders during the worst minutes. No historical data shows this.

## Weekend Snapback
**Same trades, different luck of the draw.** My 30 versions match the lab's 30 one by one (correlation 0.97 to 0.999). The totals differ because each month
one version is chosen from a near tie. Taking the 1st to 10th best past version each month gives anything from 17% to 54%. 40.7% is one draw.

- The steadier number is the average of all 30: 31.0% in 174 days at the lab's cost, 28.7% at measured cost. All 30 made money at the lab's cost.
- **Book depth, which the lab could not measure:** for 108 of 237 entries I read Binance's order-book archive (78 in July-August, 30 random from September on).
  Half had under $10,600 within 0.2% of the price; 99% had $10,000 within 1%. A $10,000 slot pays about 0.15% impact plus the 0.05% fee, so 0.20% a side
  instead of 0.15%. Corrected result 21.4%. By month: July 2.8, August 1.9, September -6.7, October 8.0, November 9.3, December 5.2.
- One hour late still works (average of 30: 29.6%). At 0.50% a side the average is 15.3%. Trading with the move instead of against it loses 45% to 60%.
- Thin proof: 25 weekends, 18 won, t 1.3. Without the best three weekends about +1% is left. On the average of 30, a coin flip for each weekend does as well
  in 6% of draws. The weekend of 21 November gave 12 points, and crypto-linked stocks (MSTR, MSTU, BMNR) are the top names: without them the
  average falls from 27.9 to 16.2 points.
- January to June 2026, before the claimed window: 8.3%, almost all in June.
- No stock perp in the file stopped trading, so no dead names are missing from it.

For paper: trade the average of several versions, not the best one of last month, with slots of $10,000 or less.

## Files
`returns_crash_net_rebuilt.csv`, `returns_weekend_snapback_rebuilt.csv` (lab's cost), `returns_weekend_snapback_corrected.csv` (measured cost).
Crash: `c1` to `c11`; December: `d2` to `d4` (`d1_fetch.py` is the interrupted first try); weekend: `w1` to `w6`.
