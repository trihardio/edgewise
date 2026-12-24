# Round 22: 127 next steps the labs suggest

Taken from the labs' answers (`all_final.json`), unedited.

## bets
- Check the bets written before the answer for index day 24 December (YES above 1016.73 at 90c, YES above 1026.73 at 57c) once Kalshi settles, about 14:05 UTC on 25 December
- Find the hour at which Truflation shows the day's number: on about 25 days Kalshi closed the market early, at 02:19 to 03:49 UTC, because the number was out, so the answer was public while betting was open. Read the page in a browser between 00:00 and 05:00 UTC and run watch_truev.py beside it
- Record TruEV order books every minute for two to three weeks: size at the quote is the biggest unknown
- Paper-trade the frozen rule and the quote-plus-copper blend side by side. The blend had 81% right, +13.3c, t 7.3 and nine of nine months, but was found last and needs new days
- Add nickel, 11.9% of the recipe, once a free live price is found; the fit now misses it
- Watch Kalshi's empty Truflation series (AIDP, BFST, BPPI, CPI, DEAD): if they open, the same recipe method fits from the first day
- Record ERCOT's public load page by hand or from an open source if Texas peak demand is wanted; its live quotes already look sharp

## coin_books_2
- Put a cost-sized no-trade band and the three separate exchange reads into a paper twin of Big Money Lean beside the original, so paper shows whether the smaller fall is real.
- Decide one memecoin cost for paper accounts: 0.15% to 0.30% a side fits the measured books, with 1% kept as the stress test. Rassam's or the lead's call.
- Record the order book at 00:00 and 04:00 UTC for held memecoins for a few weeks: my measurement is one quiet morning.
- Fetch Bybit's account ratio for November and December 2026 and store it daily, then test it as a fourth exchange in the lean (fading Binance plus Bybit made 22.2% a year since 2022 in a simple version).
- Watch Gate's all-accounts ratio for the change Binance had (correlation with the day's price rising from about -0.15 to 0); an alarm in the app is cheap and the lean depends on it.
- Rebuild Lean All Exchanges with drift inside the 24 hours and real minute fills at 04:00 UTC in the ten coins that made most of the profit; nobody has tested those fills.
- Flow Machine with steady-swing sizing gained 4.1 points at equal risk (t 2.2) but was one of four books tried; test it with a rolling choice before believing it.

## crypto_new
- Put the three-fact Gate Crowd Book on a small paper account (top 100 coins, hourly rows added up) and compare it with +32% a year and Sharpe 1.78, not with 45%.
- Use the Gate score to resize positions of live books by up to 50%: at equal risk since November 2023 Miner All +6.7 points a year (t 2.6), Big Money Lean +7.2 (t 1.8), Winner Picker +4.8 (t 1.9), Flow v2 +4.0 (t 0.8), and shuffled scores do not match it. The score still held open interest for the volume and was picked in the same years: redo it with the three facts and a yearly choice (veto.py).
- Store Gate's hourly rows daily from now on (only about 2,000 hours are kept): it allows a faster version of the forced-side fact and a live check of the archive.
- Finish Bitfinex's liquidations from December 2022 to October 2023 (fetch_bfx.py resumes, roughly three hours) to settle whether the forced side failed only in the 2022 bear market.
- data/venues.parquet holds listing and delisting dates of every symbol on 60 exchanges since 2019, dead ones in: use it for point-in-time universes in other coin labs.
- Ranks 101 to 200 as a separate account: fixed three facts 41.0% a year, Sharpe 1.78, 2x costs 28.7%, and strict choice 20.9%, 1.47; correlation with the top 100 book 0.37. Measure real spreads there first.

## green_days
- Put round 22's reviewed books into the same procedure. With all eight tried here (hindsight, five of them reviewed) the calm account went from 56.8 to 58.4% green days and Sharpe 3.5 to 3.8 (t 1.7). The fresh-report rule for Filing Drift (t 3.1) and the sooner Vote Book (t 2.8) did most; both still need review.
- Get daily figures for the listing books, Flow Books and Shared Coin Account through December, then rerun e12_final.py: December is the only fresh proof.
- Run the 12-book greenest account on paper as a scaled sum of the existing paper accounts, renewed on the 1st, and compare its green days with the planned 50%, not with the tested 58%.
- Look for hedged books that earn on Friday and Saturday: those days were green 52% and 44% of the time in the greenest account, against 63 to 64% from Monday to Wednesday.
- Check broker margin for hedged Filing Drift when it is fully invested, with index futures as the hedge, before the US part goes above 1x.

## idx_books_2
- Put stocks thrown out of the sharia index on the do-not-hold list: 324 cases, -3.8% in 20 sessions (t -3.6) and -5.8% in 60 (t -3.0) against the average traded stock, down in 11 of 12 evaluations. Mostly small names, so test it on the Event and Rescue books
- Rerun the other IDX books of rounds 19 to 21 with 2020-24 orders at the day's average price, because sales at Yahoo's open are 0.40% too high there
- Look for other paper books that copy virtual voters or sub-accounts after they traded; the same one-session delay may cost them too
- Growth veto again when more reports exist (they start in 2019): it beat 85 to 95% of random deals but touches only about 4% of the book
- Shareholder counts per company: the idx.id free-float files start in December 2025; collect them monthly and test in 2028, or read the monthly registry PDFs if someone accepts about 36,000 downloads
- No sale for 20 sessions after a change of directors: +0.06 to +0.09 on three years of notices; look again at the end of 2027

## idx_dead
- Correct the fault note in the vault and in the round 22 brief, and point the IDX labs to scripts/research/round22/idx_dead/data/panel_repaired.pkl, which is identical to the old table from 2020 on.
- Rescue and Trend State deserve a second look before real money. On the repaired table Rescue makes 15.1% a year, 6.5% without its two best years and 10.3% at 2x costs. Trend State makes 16.8%, 10.0% and 11.8%.
- Test fills and order size next. Doubling costs takes 5 to 16 points a year from the seven single books, far more than dead companies do. Nine Books was not run at 2x costs.
- Prices for the companies still missing before 2020 (at most 46 in 2011, 17 in 2019). The list for 2009-20 is data/delisted_2009_2020.csv; a Yahoo copy made before 2019 would close most of it. The expected effect is 0 to 0.4 points a year in 2011-19. The worst case is 2 to 17 points, depending on the book.
- Add dividends before 2020 for the 115 repaired names. They count as zero now, so those names are slightly too low.

## nasdaq_small
- Reviewer: rebuild Overlooked Results from raw 8-K acceptance times and closing prices, starting with the simplest version (live.py: 20.3% plain, 14.1% hedged), because it needs only prices, volume and share counts
- Measure real quoted spreads and closing-auction fills for the current picks (HOFT 14 December, CULP and VRA 11 December): spreads are estimated from daily bars, and the edge falls to 6.4% hedged above $1m traded a day
- If the review holds, give it its own small paper account with orders of about $3,000, apart from Filing Drift; separate hedged halves had Sharpe 2.43 against 2.22 for Filing Drift alone, at a lower return (20.7 against 27.0%)
- Buying at 15:50 on the day of the release gave 19.6% plain, 16.3% hedged: test it with real 15:50 prices, which this lab did not have
- Show the do-not-hold list as a warning beside US stocks in the app and refresh it daily (today.py writes it; reasons and history in do_not_hold_2026-12-21.csv and data/dnh_rules.csv)
- Rerun the round 19 to 21 US books that hold small companies with the repaired takeover endings, since the old table booked false 50% losses
- Record backlog wording at $50-300m: +5.4% in 63 sessions (t 3.1, 361 cases), stronger since 2019; not tested as a book

## ndx_earnings
- Compare the real opening auction with the first trade for Echo's own names (NYSE, and $5m to $50m a day) with LSE ticks after 08:00 on 25 December: this decides whether 12.8% or something nearer 2.9% is real
- Compare LSE's live pre-market price at 09:24 with the test bars for a few reporters before the season starts about 12 January 2027
- Paper account for Echo with auction fills: plain rule, bar 2.5, $5m to $50m a day (this year's choice). The mean of all 16 versions made 14.8% a year, Sharpe 2.21, and needs no yearly choice
- Echo in March, June, September and December: only 10 of those months were in at the last run (32 active days, +18 bps a day, t 1.6); the daily table suggests about 3 more points a year
- Leaders that gap without a report, at the auction on pre-market prices: the daily table shows +57 to +112 bps on bad news, but their pre-market bars are not on disk
- Echo in the evening with real after-hours bid and ask quotes

## ndx_rotation
- Reviewer: rebuild Strongest Few from rule.py and a separate price download, and check first whether the result survives without NVDA, TSLA and MU. That is the weak point.
- If it goes on paper, use the simple form with a small account, and decide on a 25% limit for one name (rolling form: 33.5% a year instead of 36.6%). On 21 December the list held MRNA 36% and REGN 31%, two drug makers.
- Try the half-by-the-Crowd-Clock size on paper beside it: worst fall 33% instead of 40% for about 7 points a year less.
- Find out why few names pay inside the Nasdaq-100 but not among the 400 largest companies outside it. If it is only the three winners, expect QQQ-like returns with bigger swings.
- The leaders' night premium (about 15 points a year over their index beta) needs a cheaper way in: test real opening and closing auction costs for the most traded names before trying it again.
- Update the app's member list for 21 December 2026, and add a check that compares it with Nasdaq's quarterly changes.

## ndx_rules
- 12 March 2027 is the next known evening: with values of 26 February 2027, count members ranked past 125 and buy that many of the first in line at the close, sell at the next open. On 21 December our table had MSTR at 125 and SNDK at 126 (SNDK's share count looks broken).
- Get exact index weights and values: check whether scripts may read Invesco's daily QQQ holdings, then replace the estimated ranks. The December miss came from late share counts, not from the rule.
- Takeovers of members: the replacement is named within days of the last approval, and named replacements gained 1.7% on the notice night (42 names, t 5.2, deals included). A dated table of final approvals would show whether the first in line can be bought then; not tested here.
- Test the exit at the opening auction or some minutes after the open for the notice nights; Yahoo's first trade is the only fill used.
- Fast entry: SpaceX gained 1.6% v QQQ in its notice night. The day is known (close of the tenth trading day, new listing among the 40 largest), so log every large listing from now on.
- Thrown Out needs new events, not more versions: follow the leavers of June 2026 and each later quarterly review on paper, and rebuild the three low-weight removals of 2008 (Tellabs, UAL, Monster) if a free price source with dead companies turns up.

## ndx_stocks_in_play
- Have someone else rebuild Opening Auction Pairs, with more real auction days: on 150 days it made +14.4 bps a day net with t 1.5. About 600 days, at 20 calls a day, would settle it.
- Test whether Yahoo's pre-market quotes can deliver 09:20 to 09:27 prices for several hundred Nasdaq names in time. Without that the day book cannot run live.
- Make the paper fill the opening auction print from LSE ticks, and record at each open the borrow fee and which orders filled.
- Try the day book with shorts only against SPY: at the 09:27 price the shorts earned +58 bps (t 3.2) and the longs +13 (t 1.0).
- Constant swing sizing lifted Sharpe from 1.75 to 1.94 in one test with a level set in hindsight. Test it with a level known in advance.
- Night book: try longs only against SPY, since the shorts earn 1 bps a name, and find out why 2020 paid so much before giving it more than a small paper account.
- Day and night book on the same money: +106% a year, Sharpe 2.35, and +76%, 1.98 without 2020 (returns_day_and_night.csv). It leans on the night book's 2020, so judge it only after both have run on paper.

## nq_day
- Rebuild by someone else from raw minutes, above all the day filter and the January weights, before it goes on paper
- Find a free undelayed 5-minute NQ/ES feed with volume: 15 minutes of delay costs a quarter of the Sharpe (2.20 to 1.64)
- Test the night position after late selling on more markets (Nikkei, DAX, Hong Kong futures): it held on Russell (1.08) and Dow (0.65), so it may be the part that travels
- Use the after-big-fall finding elsewhere: trend rules inside the day lost on all four index futures on those days, so other intraday momentum rules (stocks in play, crypto on US hours) should try the same switch
- Watch the day half on paper: +0.3% in 2026 may be a pause or decay, and only new days can tell

## paper_gap
- Wire the averaged Venue Fade and Crash Net in place of their single versions, after someone else rebuilds both. This is the largest measured gain in the lab.
- Measure the average of all versions for the other books that hold one yearly pick: Small Coin Carry, Taiwan Sales, Miner All's band, Flow Machine's layer. Listing Short was measured in round 19: no gain. Cascade Rebound picks the same rule every year.
- Venue Fade: scan at about 23:50 UTC and sell at 00:00:05. Check the first sells against the 1-minute candle of 00:00.
- Discount Snapback: read the fund values again at 14:00 and 17:00 UTC for a week to see when the late ones arrive, and log the bid and ask at the close. The real spread decides between 14% and 27% a year.
- Keep the Mac awake, local time: 25 December 16:05-17:00 (Friday condor), 25 December 20:00 to 26 December 04:00 (Volatility Regime), and every hour from 26 December 11:00 to 28 December 03:00 (Weekend Snapback's first weekend).
- Compare the first real stock fills. Jakarta was closed on 24 December, so the Vote Book's six orders should fill on 28 December. Tonight's New York orders: Discount Snapback, Engines A and B, Crowd Clock, Auction Clock, Insider Scorecard and the Shields.
- Replay what I did not: Insider Scorecard's scores, both Filing Drift accounts, Kick-off Short's model, Watched Winners' voters, the Taiwan books and the two nine-book Jakarta accounts once they start.
- Filter tokenised stocks out of Coin Rotation before its market check opens, then test it with and without them on 2026.
- Repeat this comparison after about 30 trading days. Two days show that the machines run, not that the strategies earn.

## picks_coins
- Wire coin_rank.py into the crypto screener as the pick list: rank, grade, chance, stop, target and size, always shown as pairs. It ranks by Flow Book v2's own score, so do not count it as a second edge beside that book.
- Fix learn.py to score picks from the first price after the scan, then recompute the learned weights.
- Download the open-interest and long/short archive for coins ranked 101 to 200. The clean test treats them as neutral, while the live module reads the top 150.
- Add the Winner Picker and ML Book scores as a ninth family: 36.6% a year and Sharpe 1.52 against 32.4% and 1.29 on the clean data, one version only so far.
- Replace the screener's stop and target with the measured-range levels, short stops at most 60% away (60.7% a year against 62.3%, same Sharpe 2.31).
- Score the paper trades again in a few weeks by whether the rank agreed with them. So far, on 123 trades over about 18 days: against the rank -0.29R (55), with it 0.00R (34).

## picks_commodities
- Record the first two or three listed contracts of each market from Yahoo every day from now on. The fuller mix (0.86 against 0.73) needs it: carry counts at once, front against next after about a year, the season comparison after three.
- China leading the West: goods that gained more in China than here over 63 days went on to rise here, 0.72 since 2018 (0.58 to March 2024, 1.01 after). It is one of 10 versions and had no luck check, so test it on its own.
- Run both books together: each at 1x since June 2019 made 11.6% a year over cash, Sharpe 1.18, fall 13%. The portfolio step should judge that at equal risk.
- How to show commodity picks: buys and 'avoid' only, no shorts, a horizon of a quarter, with the number of agreeing families. Without agreement show no arrow, only the range and the risk: the 80% range was right 79% of the time in the West (59-68% in 2008) and 83% in China. today_west.csv is a sample.
- Recompute round 19's Trend-carry book, and other books that hold commodities after March 2024, on fund prices. The 'about zero since April 2024' verdict rests partly on the faulty prices.
- A reviewer should rebuild the China panel from the raw contracts and check roll days, tick sizes and which products a foreign account can really trade.

## picks_idx
- Compare the whole live rank with the research table once the table reaches 22 December 2026 or later, because the live voters start on that day.
- Show the new three beside the old list in the Screener for some months without an account, and score both every week. The last 11 days went against the new rank, and that sample is too small to settle it.
- Average several refits of the four learned scores: another refit kept only 4 of 9 first-three names, so a steadier top three may be possible.
- Test 'grade A or B and the app's entry fired' as its own short list: 59% up and +7.8% in 20 sessions, but only 482 stock-months and t 2.4.
- Judge exits for the picks with a yearly choice: a close-based stop at -12% or a 10-20% trailing stop with a 60-session hold gave similar or better results with a smaller fall, seen in hindsight only.
- Refit the four learned scores each January (lean.py models <year>) and rebuild chance.json.

## rule_files
- Install yaml/idx-year-high-leaders.yaml and retire idx-52w-high-hold-v10 and alt-v4. Keep its 3% risk and 10% positions, because the bot's 1% and 20% cut it to about 18% a year. Do not give it money next to 52-week Leaders
- Ask Rassam whether hourly files may run without the 5 and 15 day limits. If yes, add a per-file switch and put Opening Range Break v4 on a small paper account; its first clean evidence is hourly bars from January 2027 on
- Add a do_not_hold() word to the rule language that reads the existing list: about +2 points a year over the 18 old files since 2022 (t 1.9), +11.0 on Recovery Leaders. Test it on Year-High Leaders again after 2027, because 37.5 to 40.2% there was uneven by year
- Try buying on every day the state holds in the paper books that wait for a trigger; here that change mattered more than any gate or exit
- Give idx-recovery-leaders its own paper account if it has none: 12.7% a year, Sharpe 1.34, 28.4% since 2022, one losing year since 2010, and the least like any existing book (0.40), but only 281 signal days
- Have a reviewer rebuild Year-High Leaders from the YAML alone, especially the strength floor, since floors 3 and 4 were added after the first grid

## sure_calls
- Print the true chance that a stop or target is touched, and the 99% floor with its loss when broken, beside every plan and position size. Ready in sure.py: said 5%, happened 3.9 to 7.3%.
- Show the quarter odds with Small-Coin Carry: 24 of 24 quarters and 66 of 72 months up, 2021 to 2026, with the note that an exchange failure is not in it.
- Show the US do-not-hold list as a warning on stock pages, never as a short: the group trailed IWM 91.7% of the time over 126 sessions and avoiding it saved 25%.
- Rebuild After a Scare with long SVXY, which needs no borrow (5.7% a year at 50% allowance, fall 7.3%, in 2012 to 2026), with 2008 rebuilt and the cap in place, before it goes on paper.
- Split the touch chances by calm and wild names: said 5% was 2.9 to 6.7% inside groups, a little too low for calm names and too high for wild ones.
- Use the proof table when judging any claim: 99% needs 230 separate tries without a miss, 95% needs 45, 90% needs 22. Monthly calls need 19 years for 99%.
- Make s5_us.py fit in 1 GB (fewer facts, or every 20th evening), then refit in January 2027 together with the range recipes.

## us_books_2
- Put the 3-session freshness rule into Filing Drift as a second paper account beside the live one: it needs only the date of the last 8-K item 2.02, already on EDGAR.
- Report Day on fresh Filing Drift's free cash gave 40.0% a year, Sharpe 2.82, fall 11% (+6.9 points, t 4.9, 11 of 11 years; returns_us_report_desk.csv). The portfolio step should test this pair.
- Measure the real opening auction for the $50-300m Filing Drift picks: the 10 bps charged here comes from larger, liquid names.
- Find a free live after-hours quote feed and record bid and ask for some weeks after strong reports: the evening fills of Report Day and Insider Scorecard rest on trades, not quotes.
- Get minute bars from March 2026 on and run Report Day unchanged on them: ten months nobody has looked at.
- Report Day without the auction (evening first, otherwise only names that open 2% up, bought at 09:31): 9.2% a year, fall 5%, 5.7% at 2x costs. Easier to run than the main form.
- Check Engine A on a fifth of the rotation each weekday instead of only the first session of the week: +1.4 points a year (t 1.7, 14 of 16 years), insurance against an unlucky weekday.
- Move the IWM short of the hedged books to index futures: +0.8 points a year, better in 11 of 11 years.

## wildcard
- Christmas break as a fresh test of both forms: signal Sunday 27 December 19:00 UTC, in 20:00, out Monday 28 December 03:00 UTC. The paper account records real weekend spreads, which no archive has
- Run the changed exits beside the original paper book, not in place of it: the gain at equal swings has t 1.7 to 2.1 and needs about another year of weekends
- Seoul night pair (SK Hynix against Samsung): Binance has 116 weekday nights so far; repeat after 100 more with measured spreads, because at 8 bp a side the rolling choice had t 2.4 and at 14 bp little is left
- Filing Drift hedged fully by day and half by night: Sharpe 2.89 against 2.63, +2.6 points at equal risk, t 1.4, on Yahoo opens. Repeat with Russell futures prices
- 13F net adders and fails to deliver as a tilt, not a veto, in small-company books that trade anyway: both effects are real but too small alone
- Not tested: FDA approvals of small Nasdaq companies. The 2,142 approval dates since 2010 are in wildcard/data/fda.parquet; matching sponsor names to companies is the missing step
