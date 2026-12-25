# Round 23: 97 leads the labs left

Taken from the labs' answers (`all_final.json`), unedited.

## costs_stocks
- Record the bid and ask just before the close beside the official close for every Filing Drift sale on paper. The auction saving (+1.9 to +2.3 points a year in the book) rests on it, and 30 sales take about five months.
- Test Filing Drift's buys at the real opening auction print from LSE ticks. Purchases still pay a full half-spread plus 0.10%, about half of the remaining cost, and Yahoo's open is the first trade, not the auction.
- Jakarta's closing auction for Neural Three averaged: +3.4 points a year at half a tick, +7.3 at none. The closing price sits 0.33 ticks under the last trade before the auction (t -2.1), so measure buys and sells apart first.
- Give Discount Snapback a swap bar of 4x costs and test its closing auction prices on minute bars. I had none for closed-end funds; at 0.11% a side the old form makes 22.7%.
- Run Rescue, Trend State, Nine Books and Leveraged Engine B through the same band and averaging tests. They were not run here; Rescue and Trend State lose about 5 points a year at double costs in round 22's figures.
- Check what TLT really costs. Auction Clock pays 3.4 of its 11 points a year at an assumed 0.05% a side, while TLT's spread is about one cent.

## costs_crypto
- Wire cost_gap.orders with a shadow account that trades to the exact target, so that paper measures the saved cost directly instead of waiting years for a difference in return
- Settle one memecoin cost for all paper accounts first (0.15 to 0.30% is what round 22 measured): it decides whether the gap is worth 1 or 4 points a year at normal costs
- Resting orders for 4 hours on top of the gap: +0.8 to +1.2 points a year when 5 bps through the order fills it, -1.0 to -1.5 when 20 bps is needed (memecoins 0.15%). Settle the fill question with one-minute or trade data on the books' own trades, or with real quotes on paper
- Coin Pick Book pays 13.2% a year in costs with memecoins at 1% (9.2% at 0.15%), the most of all books. Gap 0.05 gives +3.7 points (t 3.2) for 2022 to 2025; replay 2026 through the live code, then look at its 7 daily slices, which cause the trading
- Use the low-noise score (correlation of held with wanted book x gross Sharpe x 0.75, less cost / swing) for the IDX and US bands too: it finds the size of a band with far fewer years than past returns do
- Miner All still pays 8.6% a year with the gap (memecoins at 1%): its targets themselves change too fast, so slower signals are the next place to save

## crash_guard
- Decide which crash reading the plan should use. If every short is lost at the worst minute and the longs are kept (20.3% mark, 4.6% final at 1x), today's 2x account plans 20.1% with a 25.8% bad case, and 21.1 / 23.3 with the rule.
- 2.5x crypto with half off the exchanges: plan 22.1%, bad case 34.5%, chance of losing half 0.3%, the same risk as today's 2x. It is more borrowing with a capped loss, and on 6% of tested days one minute would liquidate. Try it on paper after the 2x rule has run a quarter.
- Let the idle half work in the IDX and US books instead of bills: plan 20.9% with a 33.5% bad case at 2x, only +0.6 points beyond the rule. It pushes the US share to 47%, over the 40% cap of the portfolio lab.
- One trading hour for both books in one account: same return, positions 13% smaller, about +1.6 points a year at double costs (mean of five bands). Worth joining with the cheaper-trading labs.
- Order book depth as a crash signal was not tested: the depth files on disk cover too few coins and days. Crash Net was not retested as a hedge either.
- Measure how often exchanges really take shorts away, and at which leverage, from public auto-deleveraging data. That one fact decides between the 0.1% and the 20% reading.

## us_desk
- When the SEC publishes the fourth-quarter 2026 data set (expected January 2027), run the frozen rule (data/FROZEN.txt) once on October to December 2026: a full season of large-company reports nobody has seen.
- Reviewer: check that a market-on-open order gets the largest print of the first 40 seconds, and rebuild the account from acct.py's rules; blind.py already gives 48.7% uncapped with the reviewers' own scores (43.3% with mine).
- Extend the live Filing Drift scoring to companies above its present size range and add the day score s; the US Desk cannot trade without them.
- Record paper opening fills against the official opening auction from the first day, by size of auction, to replace the 25 bps charge with a measured one.
- Shorts of the worst reports: test limit-on-open orders that refuse a bad auction, because the edge after 30 bps was still +1.60% (n 214, t 3.2).
- Double size of Report Day and Session Reports: 64% a year uncapped, Sharpe 3.3; consider it only after the single size has proved its fills on paper.

## nq_shares
- On Monday 28 December log LSE's stream and Yahoo's one-minute bars for QQQ against the clock, from 21:30 to 05:00 local, to measure the real delay.
- Ask the broker two things: has it dropped the $25,000 day-trader minimum, and which house margin applies to QQQ by day beside 3x funds and small caps. This decides whether the steady account needs $34,500 or about $64,000.
- Test other books that are flat every night for the same place on top, since day-time margin is free: the middle day has room for about 2x, and half of that is still unused.
- Size on top at 1.5x adds 4.5 to 5.1 points instead of 3.2 to 3.6; decide after a year of paper, because margin room is under 1.5x on a quarter of days.
- Find out why the day half fades (2026 +2.8%): compare the size of late trends after the first break by year, on QQQ, SPY and SMH.
- Compare the opening-auction price of QQQ with the first 09:30 print from LSE ticks, about 20 days, before the night half is trusted with money.

## all_versions
- Unlock Short: freeze the present version (30 days, 20% jump, age 30, alts hedge) or hold five horizons; stop choosing each January. Five horizons made 15.1 / 1.36 / 10.1 (2x costs 13.7), but there are only 74 episodes on 48 coins since 2022.
- Use the skill test (skill.py) before giving any new book a yearly pick: where the rank correlation from past to next year is near zero, average; where it is clearly positive, pick.
- IDX picks: average six refits instead of two if the list should jump less. Two separate groups then share 87% of the first three names against 80%. The return stays the same.
- Big Money Lean trade band: in round 22's simulator a band of 0.25%, scaled by each coin's cost, made 71.3% / 2.17 with the 20 picked versions against 54.2% / 1.74 without one (57.6% against 31.0% at 2x costs). Three bands were tried on the full sample, so it needs a rolling choice; compare with lab costs_crypto.
- Books with a yearly pick that I did not test: IDX event book, Engine A's size, Kick-off Short, Watched Winners, the US shields.
- Rebuild Flow Machine's two-layer form with memecoins at 1% a side and December 2026 added before wiring; my data end on 30 November 2026.

## paper_gap_2
- Repair stock_book.py:94 today, then check that both Engines book 24 December. My play on Yahoo's 07:57 bars gives Engine A 99,950, Engine B 99,906, Crowd Clock 99,967, Insider Scorecard 99,988, Discount Snapback 100,955 and both Shields about 99,950 to 99,954. The fund accounts wait for fund values that Yahoo does not have yet; that is not a fault.
- Keep the Screener's open-interest reads out of 00:00 to 00:15 and 04:00 to 04:15 UTC, or cap them at 300. Then see whether Flow v2 trades by 00:03 for a week.
- Use group_rules.csv for real money: the group over its keep line, the account not under its end line, and a replay that agrees within 0.3% a month. All coin accounts together: keep at +12.9% on 31 March 2027 or +14.0% at the end of 2027, end at -3.8% or +8.6%.
- Rerun december.py and dec_sim.py on 31 December and at the end of January. They replay nine books on what was known each day, and are the cheapest unseen proof for the flow books (December so far: Flow v2 -1.5%, Flow Machine -4.6%, ML Book -3.1%, Miner All -1.8%, Winner Picker -8.1%, Lean +3.1%, Lean All +2.7%, Lean OKX +4.2%).
- The flow_backup lab should look at 2 to 24 December: bitcoin fell about 25% from 2 to 4 December and the flow books stayed weak afterwards.
- Replay what was not covered: Listing Short, Bounce Short, Unlock Short, Team & Fund Exit, Small-Coin Carry, HLP and Coin Rotation got no new weight replay. Watched Winners' voters, Kick-off Short's model, Filing Drift's parsing, and the Taiwan and Jakarta accounts after their first sessions are also open.
- Small-Coin Carry lost 5.6% on 2 and 3 December in the reviewer's own file, close to its worst fall ever. Test a smaller size or a crash rule for it.

## one_account
- Find out whether OKX pays USDG rewards on margin in use, and to accounts from Indonesia. OKX shows 3.50% a year and a 0.98 margin value (okx.com/ul/F09h3d), but only a copy of its help page says margin in use keeps earning. At 1.4% a year over all coin money it adds 0.6 points to the aggressive account.
- Credit interest on idle rupiah in the live Vote Book account. Rupiah money-market funds averaged 4.5% over the year to May 2026 (Bareksa), about what the test assumes.
- Build one paper account that holds the six books together, so that evening-out, top-ups and the bills rule are tested as one account.
- Use this rule to give up on a book: 2.3 standard errors under its plan since the start, checked every quarter after the first year, money to the others. It drops 7% of good and 28% of dead books in three years, costs nothing if all are alive and adds 0.6 points if a quarter are dead.
- Prune the paper menu to about 30 accounts. One book per bet above 0.5 weekly correlation, chosen each January from the past, made +2.6 points at equal swings (0.0 to 5.1). First to go are twins: Flow Book v2 and Big Money Lean without the list, Flow Machine, one Winner Picker, Engine B, the old Vote Book, Nine Books without the list, one of the two Shields, Coin Rotation without trend, Taiwan second board. See menu.csv and missed.csv.
- Do not judge single books after one year: with no edge anywhere 10 of 64 still show a Sharpe above 1, and with every plan right 42% are under bills. Judge the six together (13% chance of being under bills after a year).
- Combine this rule with whatever crash_guard finds: at a crash 1.5 times as deep as assumed the aggressive bad case is 43% with or without it.

## idx_weak
- Build the daily idx.id report reader for the weak-quarter flag before the March 2027 filing season, in place of the Report Vote Book. It needs only quarter profit, shares and price.
- Test the flag inside the voters' own rankings of the Vote Book, so that the next-best stock takes the place. I only cut targets and spread the money over the other names.
- Any rights issue on weak days: own return -18.0% in 60 sessions (56 cases, t -5.2, median of all cases -13.3% against the average liquid stock). Try it as a do-not-hold flag from the first notice.
- Keep idle IDX rupiah in dollars with a slow sleeve (the lowest idle share of the last 20 sessions). The fast one gained 0.08 Sharpe in dollars at 0.5% a side and lost it at 1.5%, so turnover decides. The real price of a rupiah-to-dollar trade must be measured first.
- Rerun Rescue, Event Book and Quarter Opener with sales of 2020-24 at the day's average price: their simulators still use Yahoo's open.
- Ask whether Recovery Leaders is needed as its own account at all: it is full in the same rallies as the Vote Book and lowers the portfolio's planned growth by 1.1 points.

## commodities_2
- Reviewer: rebuild the 11-goods mix in whole contracts with real quotes. Measure the spread of MHO, MRB and the small grain contracts; without heating oil and gasoline the $40,000 book makes 0.60 and the $100,000 book 0.52.
- Portfolio lab: decide whether futures on top of invested money are allowed in the plan. The same mix scores -0.8 with its own money and +0.6 on top, so the choice of form matters more than the signal.
- China Ranks back to 2005 on the repaired main-contract series (44 products now in commodities_2/data/cn0): its trend facts can now be tested on 14 fresh years. That would settle whether 7.4 years of 0.80 were luck.
- Find which Zhengzhou goods opened to foreigners in January 2026, then test China Ranks again on the full open list. Nickel and lithium carbonate are confirmed and already in.
- Chinese goods on Western shares: rebuild with dead companies (US Steel, the coal bankruptcies), equal risk a good and not a share, and no aluminium. All 14 versions averaged made 0.53 since 2010; it needs to survive without Alcoa, Century and Teck.

## wildcard
- Measure real USDJPY quotes at 08:30, 09:54, 09:55 and 10:20 Tokyo on pay days and at 15:59 London at month end: cost alone decides whether Fix Clock earns. Next dates 30 December, 31 December (Tokyo shut), 5, 8, 15, 20, 25 and 29 January
- Test Fix Clock on CME yen futures quotes: my estimate from tick and commission is 1.4 bp a round trip against about 1.0 to 1.1 charged for 2026
- Tokyo index funds sell for their payouts on 8 and 10 July: the Nikkei gained 54 bp the next day (t 2.2, 25 days since 2011). Needs more years or the TOPIX
- Oil after days over 3%: it kept rising for two hours after the 14:30 settlement since 2018 (up days +25 bp, t 3.0, 107 days), found by accident and not tested on fresh days
- Nikkei 225 replacements: the names by year are on the Japanese Wikipedia page, but announcement and effective dates and stock codes are missing, and there are only about 45 regular additions since 2010
- Month-end hedging with more currencies and each market's own share index, not only the S&P: the slope on the month's move has t -5.4 over 291 months, but four pairs earn only 0.47% a year after costs

## flow_backup
- Lean with one fixed band of 0.1% instead of the half-year pick: +0.5 plan points at 1x and 2x without any new data. Someone else should check it on Lean All Exchanges and against the band the live modules really use.
- Store Bybit's account ratio daily even if the lean change is refused: Binance's ratio already broke once, and Bybit's stands on its own since 2022 (Sharpe 1.51 as the crowd of the Binance lean, against 1.28 for Binance's and 0.96 for the best of 24 shuffles).
- A drop rule for the Flow Book, written down now: out when its last 365 days lost money, back in above +7%, on paper in between. On simulated paths it costs 0.4 points a year if the edge never dies and wins 0.5 if edges die at 10% a year. It never triggered since 2022. A losing year predicts little (rank correlation 0.10 to 0.16 over single-fact books), so it is a belt, not an edge.
- Halving the Flow Book's money costs 0.8 plan points if the edge lives and returns 3.0 if it dies while still held. Rassam's choice; worth it only if he puts death above about 1 in 5.
- Rerun the Backup Book for December 2026 with Winner Picker's real positions (this data ends on 30 November) and compare with the live ml_picker account.
- Read taker buying on a second exchange (Bybit or OKX trades). It is the same edge, but the largest book would no longer hang on one exchange's data field.

## fda_small
- Add failed-trial wording when the opening is less than 10% lower (175 cases, -5.7% in 21 sessions, t -4.1): the flat 5% form goes from 10.8 to 12.1% a year. Seen on the full sample, so it needs a fresh check first.
- Collect IBKR's shortable list every evening from now on. One day's list carries the whole borrow assumption of every US short we have.
- Size: at twice the size the book makes 16.6% a year with a 29% fall and 7.1% at double costs. Decide after 30 paper positions.
- Openings 80%+ higher without any 8-K: +20.9% net a trade and 84% winners, but only 48 cases, fees of 58% a year and a worst trade of -247%. Defined-risk puts would be the way to test it.
- Approvals of new uses (2,946 efficacy supplements are in fda_small/data/appr.parquet): get_month.py SUPPL asks them in about 20 minutes; the wording test suggests about half the effect of a first approval.
- Part A on foreign drug companies with 6-K filings: same sign (-3.4% in 21 sessions, t -1.2, 92 cases to February 2025). Extend the filing list to 2026 for more cases.

## night_overlays
- Ask the broker for day, evening and holding margin on ten current small-company names. It decides this overlay and matters for the US Desk and the day half too.
- Measure real closing-auction fills of small companies on the US Desk's paper account: they decide Overlooked, Filing Drift and the desk's cheaper sales together.
- Overnight Auction Pairs with measured auction costs in names over $50m a day, longs only against SPY: it is one of the few books that is truly free of day margin. At 5 bps a side it is dead at double costs, and real auctions since 2022 gave only +9.5 bps before costs (t 0.3).
- Test the planner without the fixed link of coin crashes to March 2020 for every US book in the plan, not only the night one.
- If the US money passes about $200,000, run the day half in micro contracts: with 8% margin it is almost never cut, and Overlooked at full size then adds +0.8 / +1.3 at 1x, but still -0.8 / -0.7 at double costs.
- Overlooked with the desk's own hedge filter: +0.7 / +1.0 planned but only +0.2 / +0.6 tested. Not worth more time unless the hedge is set for the whole US account at once.

## flow_alarm
- Put the fall alarm into the round 23 portfolio's own simulator with its new books (US Desk, Nasdaq day half, netted coin account). The tests here use round 22's six books.
- Find real deaths to measure how often books die: published signals after publication, or the dropped books of rounds 1 to 18 with their later returns. The value of any alarm depends on that rate, and every table on disk holds survivors.
- Hold less of a book from the start instead of finding its death: flow_backup's half-size Flow Book costs 0.8 points alive and returns 3.0 dead, and it works on day one, while the alarm needs about a year. Test both together.
- Ask why Jakarta books do worse after a bad month (next 21 days about 0.7 Sharpe lower). It may be the market's breadth, which the regime rules already read.
- Test the alarm on the summed result of a group (the 13 groups of group_rules.csv): a group has more evidence a day than one account.

## day_overlays
- Have someone else rebuild Day Picks all US, first with an exchange list as it was on each date for the NYSE half too: today's list hid the worst day of the Nasdaq half.
- Measure NYSE opening auctions with LSE ticks (first 6 seconds, about 15 names a day on random days) once the allowance is back: the test charges NYSE names the loss measured on Nasdaq.
- Test a free 09:20 to 09:27 price source for a few thousand US names; without it Day Picks cannot run live.
- Day Picks on $100m+ names with the 4% cap: Sharpe 1.09 and 1.34 since 2022, 0.66 and 1.00 at double costs, but only 0.88 in 2015-21. Seen after the fact, so it needs fresh days.
- Ask the broker for its real margin table (currencies, 3x funds, small companies, shorted volatile stocks) and the smallest currency commission before Fix Clock runs at 3x.
- Check other books that use today's exchange list for vanished names, above all those that sell short: a missing squeeze flatters a short book more than a missing bankruptcy hurts it.
- The nine funds for 2020-22 are not on disk. After nine losses in 2023-26 they are not worth the LSE rows.
