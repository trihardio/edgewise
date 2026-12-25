# Lab us_desk: one US account that works all day (round 23, 25 December 2026)

**One account survives: the US Desk. 40.4% a year at $100,000, Sharpe 3.15, worst fall 8%, 27.3% at double costs (2016 to 21 December 2026, dead companies in).**
In the place of Filing Drift it adds **1.5 points a year** to the plan of round 22's six books at the same bad-case fall (crypto at 1x and at 2x; under 0.5 is noise).

## The account
One pot. Positions are lots that are never resized; nothing is refilled at night.
1. **Filing Drift, fresh news, all 54 versions at once** (each version gets 1/54 of the money, each place 1/10 or 1/20 of that). No pick in January. Short IWM against it by the yearly form (full size while IWM trails SPY over 21 or 63 sessions).
2. **Report Day.** US companies of $500m or more, price $2+, half-spread under 0.5%, a fresh 10-Q or 10-K (results out at most 2 sessions before) accepted between 15:55 of the last session and 09:00. Market-on-open order, sold by a market-on-close order the same day.
   Weight of a name = the mean over 27 versions: three scores (21-session score g, day score s, both z), over .90, .95 or .98, the best 5, 10 or 20 of the day. One name gets 11.7% at most, and never more than 0.1% of the stock's 20-day daily money.
3. **Session Reports (new).** The same filter and weights for reports accepted 09:00 to 15:30: market-on-close order that day, sold at the next close, with cash that is free (order up to 0.3% of daily money).
4. The rest sits in Treasury bills. If this is the only US account, **Leveraged Engine A with up to 10% of the account**, a fifth of its weekly check on each weekday.

Money: 37% in small companies on average, 12% in Report Day on its days. No loan is open at night on purpose; price moves pushed the invested money just over 100% on 14 days with Engine A inside.
Margin: under Regulation T (50%, short 30%) never over 84% of equity. If the broker asks 100% for small companies, 3.6% of days go over. The rates are round assumptions: ask the broker.
The pattern-day-trader rule and its $25,000 are gone since 4 June 2026 (FINRA Regulatory Notice 26-10, finra.org/rules-guidance/notices/26-10); brokers may phase the new intraday check in until 20 October 2027.

| $100,000, after costs | a year | Sharpe (over bills) | fall | 2x costs | 16 | 17 | 18 | 19 | 20 | 21 | 22 | 23 | 24 | 25 | 26 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Filing Drift alone, all versions, hedged | 23.5% | 2.43 (2.17) | 6% | 16.4% | 14 | 28 | 15 | 24 | 28 | 10 | 32 | 23 | 28 | 28 | 29 |
| **US Desk** | **40.4%** | **3.15 (2.94)** | **8%** | **27.3%** | 23 | 46 | 46 | 45 | 24 | 19 | 58 | 55 | 43 | 37 | 53 |
| US Desk with Engine A up to 10% | 44.6% | 3.19 (2.99) | 9% | 31.0% | 25 | 54 | 45 | 50 | 33 | 23 | 55 | 57 | 47 | 49 | 55 |

- Without the best year 38.8%. Against Filing Drift alone +13.1 points a year (t 7.7, 10 of 11 years); at equal swings +6.8 (t 4.8).
- Green: 58% of days, 66% of weeks, 77% of months. Worst day -3.1%, worst month -2.9%. Beta to SPY 0.11.
- Report Day: 4,325 trades on 1,152 days, 53% win, +0.53% on average after costs (+4.1% when right, -3.5% when wrong). Session Reports: 1,206 trades on 595 days, 54% win, +0.42%.
- By account size (orders capped): 42.7% at $30,000, 35.3% at $300,000, 30.2% at $1 million.

## Round 22's 40% rebuilt
On the repaired table, in one pot, at round 22's cost charge (the whole spread both ways plus 20 bps) and without evening orders the pair makes **35.0%**, Sharpe 2.69, fall 12%, but only 15.5% at double costs. The cost charge was the open question, so I measured it.

## What I measured
- **Evening fills do not exist for a small account.** LSE's ticks hold trades only, no bid or ask. 79 of 338 evening reports had no trade from 15 minutes after acceptance to 20:00, and three of three names I looked at tick by tick had none in the five minutes when the order would go in. Evening buying is out.
- **The opening auction costs 6 bps, not a spread.** 712 real openings of the picks since 2022: the auction (largest print of the first 40 seconds) is 6.0 bps dearer than the first print (median 0), the same for narrow and wide spreads. Sales are market-on-close at the official close.
  I charge 25 bps a round trip (10 for the opening, 10 for moving a thin auction, 5 for commission and the close). At 55 bps the desk makes 35.3%, at 85 bps 30.5%.
- The median auction is $128,000 at LSE, 0.58% of the stock's daily money. That sets the order cap.
- Filing Drift's own openings (383): -0.3 bps on average, but the median auction at $50 to 150 million is only $4,600. Its charge of about 60 bps a side stays.

## Fresh proof (rule frozen first: `data/FROZEN.txt`)
March to 11 September 2026, prints nobody had downloaded: 127 Report Day picks, auction to close **+1.42% after 25 bps** (median +1.05%, 59% win, 46 days, by day t 2.0); the auction was 7 bps cheaper than the first print. August alone made only +0.5%.
Two honest limits: the daily results of those months were already in the table and round 22's reviewer had seen them, so only the fills are new. And the table has no scored reports of large companies after 11 September, so the desk's 2026 has no Report Day trades in the autumn season.

## Luck and rebuilds
- 60 shuffled scores in the whole account: mean 17.2%, best 20.4%, all below Filing Drift alone (23.5%).
- **Scores that other people built** (reviewers of rounds 21 and 22, another table, other models): Filing Drift + Report Day makes 48.7% uncapped, Sharpe 3.30, 34.3% at double costs. With my scores 43.3%.
- Session Reports: the scores were never fitted on such reports, yet over .95 they make +0.7% over IWM to the next close and under .50 they lose 0.2% (t -5). 100 shuffles: best 1.1% a year against 6.3% before costs.
- Rolling choice among nine account forms each January takes the largest one every year (everything at double size: 64% uncapped). I claim the single size.

## What it adds to the portfolio (round 22's own yardstick)
| in the place of | planned a year (crypto 1x) | bad-case fall | added at the same fall, crypto 1x / 2x | tested 2022-26 at equal swings |
|---|---|---|---|---|
| round 22's six | 13.2% | 25% | | |
| US Desk for Filing Drift | 14.8% | 25% | **+1.5 / +1.5** | +1.4 (t 0.9) |
| US Desk with Engine A for both US books | 14.9% | 26% | +1.2 / +1.4 | +2.9 (t 1.6) |

## Dead ends
- Overlooked Results in the same pot: -2.5 points at equal swings. As a free stream it seemed to add 1.0; in one pot it takes the money of better trades.
- More Engine A: at 20 or 30% of the account the Sharpe ratio falls; on all free money 1.68 and a fall of 28%.
- Report Day names kept 1 to 5 sessions longer against IWM: +0.6 to +1.3 a year (t about 1), nothing at equal swings.
- Session Reports bought 20 minutes after acceptance instead of at the close (298 cases on LSE minutes): +0.34% more, but it costs a half-spread of about 0.24% against almost nothing in the closing auction. Too little to change the rule. At the close itself the same cases made +0.98% to the next close (t 4.5).
- The worst reports sold short for the day: +3.0 points at equal swings on paper, but their real auction is 11 bps worse (25 from March 2026 on) and my limit, set before I looked, was 10. Out for now.

## What could break it
- Auctions before 2022 were not measured, nor auctions of companies that died (LSE holds living ones only). Names without an opening price are left out; buying them at no gain costs about 0.6 points.
- 2020 lost money in Report Day (-8%); its worst fall alone is 14%.
- The day needs the filing read and scored by 09:25 and by 15:45, and a broker with market-on-open and market-on-close orders and a short in IWM.
- It is 0.65 to 0.69 correlated with Filing Drift fresh hedged and 0.74 with round 22's desk: it replaces them, it is not a second bet.

## Tier: WIN
Live sources: SEC EDGAR (filings, XBRL, 8-K item 2.02), free daily prices; opening and closing prices from the daily bar (6 bps measured gap). Missing: a live score for companies above $300 million (the paper book scores small ones only) and the day score s.

**Keep** if by 30 June 2027 at least 200 Report Day trades average more than +0.20% after real opening prices and 25 bps, and the opening costs under 15 bps. **Drop** if they average below 0, or the account falls 15% before that date. In between: decide on 31 December 2027.
Also due: when the SEC publishes the fourth-quarter data set (January 2027), run the frozen rule on October to December 2026, about 300 picks nobody has seen.

289 versions (`trials.csv`). Files: `score.py`, `cand.py`, `prep.py`, `acct.py` (simulator), `rdlib.py`, `final.py`, `final2.py`, `pf.py`, `blind.py`, `new.py`, `ticks.py`, `fetch.py`, `auct*.py`; outputs in `data/*.txt`.
