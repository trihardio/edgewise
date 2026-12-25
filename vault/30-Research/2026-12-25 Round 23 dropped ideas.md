---
type: research
status: done
tags: [research, crypto, idx, us, nasdaq, forex, commodities, round-23]
source: claude
updated: 2026-12-25
---

# Round 23: the 154 ideas that were dropped

Each lab's own list, one line an idea, with the number that ended it. Nobody rebuilt these numbers; only the winners were reviewed ([[2026-12-25 Strategies round 23]]). 75,784 versions were tried in all.
Code and notes of a lab: `scripts/research/round23/<lab>/`. Retry an idea when the data, the use or the market is really different.

## costs_stocks
- Netting the Vote Book and Neural Three in one IDX account: turnover 11.8x against 11.6x in two accounts, +0.01 Sharpe. They seldom trade against each other.
- Trading IDX at the day's average instead of the open: Vote Book 34.0 against 34.8% a year, Neural Three 41.9 against 42.8%.
- Avoiding wide-tick IDX prices: those stocks earn as much as the rest before costs. No entry above a 0.8 or 1% tick 0.00 to -0.04 Sharpe; a tick penalty in Neural Three's ranking -0.17 to +0.10.
- Fewer IDX sales: selling an unwanted Vote Book name only after 3 to 20 days costs 0.03 to 0.45 Sharpe. Smoothed Vote Book targets +0.01 to -0.19.
- Vote Book bands that grow with a stock's own cost: no better than one band for all (+0.12 at best at 3%, traded to the target).
- A wider Vote Book band traded to the target, without the edge rule: only +0.04 to +0.10 Sharpe for bands of 2 to 4%.
- Averages and wider bands for Neural Rank (-0.09 to +0.01 Sharpe) and the 52-week Leaders (-0.08 to -0.14).
- Jakarta's closing auction for the changed Vote Book: -0.02 Sharpe at half a tick a side. The averaged Neural Three gains +3.4 points a year there, unproven.
- Leveraged Engine A: pays 2.2 points a year. Other bands -8.2 to +1.2 a year (best t 1.2), units left alone +0.05.
- Crowd Clock: pays 0.5 points a year, wider bands lose 0.1 to 2.2.
- Auction Clock: pays 3.4 points a year at 0.05% a side; wider bands +0.1 to -2.6.
- Buying Filing Drift at the first close instead of the open: -2.6 points a year even at auction cost. The first day earns +1.8%.
- A spread filter for Filing Drift: the widest group (0.9 to 1.6% a side) earns +7.7% over IWM in 21 sessions for 2.3% there and back, the best group before costs.
- RWM for the IWM short: +0.2 to +0.3 points a year, less than TWM (+0.5).

## costs_crypto
- Another hour of the day: 23 hours, five books. 01:00 UTC +0.3 points a year, all others -0.2 to -1.8; the leans +0.5 to +1.9 at 10:00 to 13:00 and about -4 in the evening, which looks like noise
- Moving only part of the way to the target each day: best +1.4 points at 1x on the low-noise score, against +3.5 for the gap
- Smoothing the target first, then the gap: +1.9 (2 days) and +0.8 (4 days) against +2.7 with the gap alone
- Trading to the target instead of the gap's edge: worse in all ten families of gaps
- Netting Flow and Lean without a gap: -0.3 points a year at 1x, +0.2 at 2x. Netting seven books on top of the gap: +4.4 against +4.5 without netting
- Choosing the gap by the best past return: picks far too wide gaps, +0.9 a year at 1x (t 0.6)
- Separate gaps for adding and cutting (0.10 and 0.03): about +0.5 points more at 1x with 1% memecoins, under 0.1 at 0.15%; not worth a second number
- Leaving small old positions open when the target is gone: +1.7 to +2.1 against +2.7 when they are closed
- Flow Book v2 and Miner All at paper costs (memecoins 0.15%): fixed gap 0.05 gives -0.1 and -0.1 points a year from 2023, they already have a 0.2% band

## crash_guard
- Cap per coin on the summed exposure, 0.5 to 3% of the crypto money: -0.8 to -20 planned points at the same bad-case fall. Caps of 1% and more that move the money to other coins make the crash loss 1.02 to 1.09 times larger.
- Legs balanced by volatility or coin age instead of dollars (crash beta), 16 versions: +0.2 at best, -11.6 at worst.
- No longs or no positions in young or thin coins, 9 versions: best +0.8 (no longs in coins listed under 60 days), the best of about 50 weight rules, so noise.
- Smaller long leg as a standing short, x0.9 / 0.8 / 0.7: +0.3 / -0.7 / -1.8 points.
- Half or no size in 13 pre-crash states (funding, open interest, open interest over volume, dispersion, calm, run-up and others): -1 to -22 points. Funding stood at the 63rd percentile before the early crashes and the 41st before the later ones.
- Stop orders at 10, 20, 30 and 50%: the mean later crash day goes from 0.7% up without stops to 0.6% down with 10% stops and only 0.2 to 0.3% up with 30 or 50%. On 10 October 2025 a 50% stop turned +2.4% into -3.9%; a 10% stop did better on that one day.
- Selling the longs 5 to 15 minutes after the exchange takes the shorts away: up to 9.6 to 14.3% lost for good at the worst minute of 10 October 2025, against 5.8% when the longs are kept (1x).
- Bitcoin puts, 7 days, 10% under the price: cost 5.1% of the crypto money a year (priced by formula, no option history), worth about 4.0% on 10 October 2025.
- Three or four exchanges instead of two: +0.0 to +0.6 points.

## us_desk
- Evening buying of Report Day: LSE ticks hold trades only (no bid or ask), and 79 of 338 evening reports over .95 had no trade from 15 minutes after acceptance to 20:00
- Overlooked Results (repaired, hedged) in the same pot: -2.5 points a year at equal swings at half size, -6.0 at full size; as a free stream it had seemed to add 1.0 because it did not compete for the same cash
- Engine A on more of the free cash: 20% of the account adds nothing at equal swings (+0.3), 30% costs 1.6 points; on all free cash Sharpe 1.68 and a fall of 28%
- Report Week idea, names kept 1 to 5 more sessions against IWM: +0.6 to +1.3 a year (t 0.7 to 1.1), 0.0 to +0.2 at equal swings
- Worst reports sold short for the day: +3.0 at equal swings on table prices (t 2.4), but their real auction is 11 bps worse (n 214) and 25 bps worse from March 2026 on (n 51), over the 10 bps limit frozen beforehand
- Session reports bought 20 minutes after acceptance instead of at the close: +0.34% more (298 cases) against a half-spread of about 0.24%
- Report Day at round 22's cost charge (whole spread both ways plus 20 bps): the pair made 35.0% but only 15.5% at double costs

## nq_shares
- Night half abroad (20 index funds on their home exchanges, hourly bars 2024-26): nights after late selling beat the others in 10 of 20 markets, equal mix net Sharpe -0.15; DAX 0.26, Nikkei -0.07, Hong Kong -1.36. The same coarse form still gives QQQ 1.09 and SPY 0.98.
- QQQM instead of QQQ: day half at $13,500 Sharpe 1.75 against 1.79, at $5,000 1.27 against 1.71 at the 30% step 1.42; more shares and more cents.
- Following every signal change at IBKR: 16 orders a day, Sharpe 1.48 at $25,000 against 2.07 with the 25% step.
- SMH as a third market for the day half: gain 0.13 bp a day, t 0.3.
- Day band on gold (GLD), 2020-26: net Sharpe -0.14.
- Whole book with money of its own inside the six-book account: adds 0.8 to 1.5 points against 3.2 to 3.6 for the day half on top; with the night half beside it the gain falls to 2.0 to 2.9.
- Trading the book on Binance's QQQ perpetual: roughly 7 bp a day in fees at 0.05% a side against about 6 bp earned before costs (an estimate, not a run).

## all_versions
- Taiwan Sales, main board: all 27 versions in one account 18.4% a year against 25.8% for the yearly pick (t -3.4); the nine with the mixed score 23.4% (t -1.6). Keep the pick.
- Taiwan Sales, second board: all 27 made 24.2% against 29.1% (t -1.9); nine with the mixed score 29.7% (t 0.2). A set of four made 33.7% (t 1.5), but I picked it after seeing the table. Keep the pick.
- Taiwan sales on publication day: all 84 made 32.5% against 40.3% (t -2.8); best five each January 37.4%. In whole lots at TWD 3.2m the best five make 18.1% against 33.6%. Keep the pick.
- Quarter Opener: all 24 versions lose 2.3% a year against +16.4%, because three of the four parts of the quarter do not pay. Six versions of the first part made 18.0% (t 0.3) in 2021-26 but 5.4% against 8.1% (t -2.0) in 2010-20. Keep the pick.
- Calm in Bulls: all 120 versions 0.2% a year against 10.6%. Gate chosen each January and its 24 versions held: 12.0% / 0.93, no proven gain (t 0.5). Inside the bull gate all 24 made 15.1% against 12.8% for the best five (t 1.1). Keep.
- Crowd Clock: all 1,152 versions 15.4% / 1.08 against 16.5% / 1.11 (t -0.7). Keep.
- Auction Clock: all 216 versions at the live book's swings 10.4% / 0.90 against 10.0% / 0.87 (t 0.4). Lower fall, no proven gain. Keep.
- Four learned IDX scores: twelve refits +3.98% a pick in 20 sessions against +3.93% for two, 53.6% up against 53.5%. Adding the forests of one or two earlier Januaries makes it worse (+3.73%, +3.66%). New Three account 16.7% a year with twelve refits, 16.3% with the shipped two, 15.5 and 16.9% with other pairs.
- Big Money Lean, all 243 versions instead of the 20 picked: 52.3% / 1.86 / fall 18.7 against 54.2% / 1.74 / 24.0 (t -0.5); with both lean accounts in one 59.0% against 69.2% (t -1.6). Keep the 20.
- Flow Machine, five fact rules averaged as well as the layers: 30.7% against 31.9%. All four layers in equal parts 31.6% / 1.86: no gain.
- Unlock Short, five horizons at a 20% jump: 15.1% / 1.36 against 8.1% / 0.65 for the yearly pick (t 1.3). The version held now, kept all along, made 15.8% / 1.41, so switching today gains nothing.

## paper_gap_2
- A stop set at the fall a sound book of that swing shows 1 year in 10, instead of 1.25 x the tested worst fall: 188 series over three years, 1.41 against 1.56 a year in units of the swing for books with a good start (no stop 1.82). The series are mostly past winners, so every stop looks worse than it is.
- Settling new against old version of a book on paper: 16 pairs need 14 years (Nine IDX Books with the list) to 750 (Crash Net) at half the tested gain, two never.
- Judging a single account by its own paper result within a year: at its planned return an account passes 23% of the time on average, against 11% for one without an edge. Middle time needed 36 years; only 5 accounts need under 7.
- The idea that all coin books are one bet: only Flow Book, Flow v2, Flow Machine, ML Book, Winner Picker and Miner All share one. Lean is a second bet (-0.2 to -0.3 alike in positions). Venue Fade, Upgrade Fade, Unlock and Carry stand alone.
- The idea that the loss is mostly cost: cost is $2,775 of $11,150 (25%), and $1,540 of that was opening the books once.

## one_account
- Evening out more often: daily costs 1.1% of the account a year, -1.6 points of growth in the paths and -3.4 points of return on real days; weekly -0.6 and -2.2.
- Evening out only once a year: +0.4 in the paths, but -2.0 a year on real days at equal swings (-3.2 to -0.8).
- Bands around the weights: 20/30/50% looked at weekly give +0.3/+0.3/+0.4 in the paths and +0.9/-0.4/-0.2 on real days. A 30% band looked at monthly costs 0.4 (aggressive) to 0.65 points (steady) on real days. Noise.
- Picking the evening-out or sizing rule each January from the past: +0.2 to +0.4 points (-0.8 to +1.4). Noise.
- Equal money in each book: -2.1 points at the same bad case, -6.2 a year on real days (-9.2 to -3.3).
- Growth weights: -1.3 at the same bad case, half-growth -0.4. With half the edge the full version has a 48% bad case.
- Tilting weights to past Sharpe: +1.7 a year on real days (-0.6 to +4.1), not proven.
- Sizing by the account's swings: 20 days -0.4, 60 days +0.7 in the paths; +0.6 and +0.3 on real days, both ranges cross zero.
- Half size after a 15% fall, back at 8%: in the paths the bad case goes from 34 to 29% for about 1 point a year. It never fired in the tested accounts. With half the edge it does not beat a constant smaller size (-0.1). On 55 real books its timing was slightly negative (t -1.4) and the fall no smaller than with a constant smaller size (30.7 against 31.3%). Insurance, not a gain.
- More coins after a fall (1.3x): -0.6 points at the same bad case.
- Dropping a book after a losing 12 months: throws out 72% of the good books within three years and costs 0.3 points.
- Freed coin money in the other four books instead of bills: +1.3 points of plan but +1.3 of bad case; on real days +3.1 a year but +0.1 at equal swings (-0.2 to +0.5). Only more risk.
- Changing the share of crypto at 2x: 30/35/40% of the money plans 17.5/18.0/18.4% with bad cases of 33/35/38%. No best share.
- Interest on Neural Three's idle rupiah: the book is 95% invested, worth 0.4 points of the book.

## idx_weak
- Stocks thrown out of the sharia index as a do-not-hold flag (324 cases): Rescue 0.0 points a year, Events -0.1; eight books without Leaders Five +1.0 on average, and only Trend State gains clearly (+4.5, beats 80% of twins). The books hardly ever own these stocks.
- Report Vote Book as a book: 4.5% a year without 2025 (round 21). The same facts work better as a flag.
- A broader bad-report flag (surprise, earnings yield, return on equity and cash flow together): +1.9 points a year over eight books, t 1.1, against +1.5 for its twins.
- The weak-quarter flag in the two IDX books of the portfolio: Vote Book sooner +0.9 a year (t 0.6), Neural Three on five weekdays -1.2. Cutting half of all reports costs both about 5 points.
- Recovery Leaders on the idle money of the Vote Book: Sharpe -0.09 to -0.22.
- Recovery Leaders with one version picked each January: 18.2% a year but Sharpe 1.51, against 1.96 for all versions together on the same prices.
- Any stock trait on weak days (breadth under 40%): 28 traits at both ends, none beats bills. Best is many years with a dividend, -4.2 points a year; state-owned companies -8.5; ridge on all ranks -7 to -10; random liquid stocks about -36.
- Weak-day picks with a short in EIDO, in dollars: -8 to -14 points a year over bills.
- Buying the biggest or dividend-paying stocks when breadth collapses: 60 versions, yearly choice -0.4 points a year over bills, mean of all versions -0.4.
- Idle rupiah of the Vote Book in dollar bills or gold: Sharpe in dollars +0.03 to +0.10 when always held at 0.5% a side, below zero at 1.5% a side; in rupiah always lower. Doing it only on weak breadth is worse.
- Rights-issue endings: 16 finished cases, -10.2% against the average liquid stock in 60 sessions. Any rights issue on weak days: -18.0% in 60 sessions (t -5.2).
- Tender offers: +1.0% in 20 sessions over the average liquid stock (t 0.4), median -2.4%. Buybacks -0.9% (t -1.4).

## commodities_2
- China leads the West, 63 days: 0.72 since 2018 becomes 0.32 when the West's moves on Chinese holidays are counted. Yuan taken off 0.53, tax and tariff days off too 0.43. In 2006-17, never tested before, about -0.1 in every form; since 2006 0.15, at double costs 0.04.
- The same on five metals nobody had tested (aluminium, zinc, nickel, lead, tin): -0.21 since 2018, -0.09 since 2006.
- China leads the West on every start day since 2018: weekly 0.45, monthly 0.32 (worst -0.06), quarterly 0.10 (worst -0.26). Dealt to the wrong goods it is matched in only 0.3% of tries, so a trace of information exists, but too small to trade.
- The West's moves during Chinese holidays as a signal: 0.12 in 2006-17, 0.12 since 2018 on 14 other goods.
- Commodity Mix plus China Ranks as a seventh book with its own money: -0.4 points a year at 1x each, -0.8 at half each. Mix alone -0.8 / -0.7, mix in funds -1.6.
- China Ranks with the 14 goods confirmed open to foreigners: Sharpe 0.48 instead of 0.80, fall 13.7%, red in 5 of 8 years.
- All 26 goods of the mix in whole contracts: +0.3 planned points on top with a $100,000 book, under the 0.5 noise line.
- Trend-carry on fund prices on top of the six: -0.2 planned points. Alone 0.22 to 0.36 since April 2024 with an error of 0.60, and it needs about 6.5x the account in dozens of futures.
- Chinese goods' moves on 30 Western shares: 0.52 since 2005 and t 2.3 beside own trend and Western goods, but 0.22 without Alcoa, Century and Teck, fall 55%, wrong shares do as well in 7%, and -0.7 points beside the six.

## wildcard
- Gold in the Shanghai morning: +1.9 bp a day from 09:00 to 11:00 (t 4.9) and a fall on Chinese holidays (t -3.5), but unseen holidays 2009-18 gave +0.7 bp (t 0.5) and 2026 gave -4.7 bp a day; rolling book -0.29% a year
- Leveraged silver and gold funds pushing the COMEX settlement: silver +6.9 bp after moves over 1.5% (t 4.8) to March 2025, then -8.6 bp (t -2.9) on 225 fresh days
- Leveraged oil funds pushing the 14:30 settlement: after moves over 1.5% Brent +4.4 bp in 2010-25 but -2.2 bp since 2018
- Clock miner over ten currency pairs, every hour and 22 kinds of day (65,520 cells, chosen each January): 0.5 to 1.3% a year, negative at double costs
- Dollar by half hour on ordinary days: under 1 bp in every half hour
- January reweighting of the Bloomberg commodity index: last year's losers lose 43 bp to the winners on business days 6 to 10 (t -2.2), the wrong way round and no bigger than in placebo months
- Stock indexes following the day into the close (eight indexes, 2010-25): +0.3 to +1.1 bp; +3 to +10 bp in London, Frankfurt and Paris after moves over 2%, but only 10 to 20 days a year each
- Standing bids under dollar-backed coins with idle cash: 1.97% a year, below Treasury bills; 0.11% with UST in (2022 -14.7%)
- Resting orders at the Tokyo fix: 0 to 6 bp over the price they fill on 84% to 20% of pay days and mostly lose in 2001-16
- Trading the Tokyo fix only when the expected move beats the cost: Sharpe 0.60 to 0.86, no better than the plain yearly pick
- Tokyo's dividend futures buying in March and September: last half hour +0 and +12 bp, 14 days each

## flow_backup
- Gate crowd score to resize live books: three clean facts give Miner All +5.5 points a year (t 2.5), Winner Picker +4.5 (t 1.7), Flow Book v2 +3.1 (t 0.7), Lean two +2.7 (t 0.8). With the facts chosen each January it is +0.7, +0.7, -1.5 and +2.4, no t above 0.5. The lead was hindsight.
- Gate rule on ranks 101 to 200 as an own book: 20.9% a year, Sharpe 1.47, 13.4% at 2x costs, but it takes 4.3 points from the plan at 2x. Real order books on 24 December: 5 to 8 bps a side for $1,000, 11 to 15 for $5,000, so the 10 bps charged is fair. Half in ranks 1-100 and half in 101-200 (27.4%, 2.01) also takes 4.0.
- Flow Book on taker buying cleaned of the coin's own price moves: +2.6 to +3.9 points a year at equal swings (t 1.8 to 1.9), but across 48 plain versions cleaning helps in 17 (2020-21), 37 (2022-23) and 18 (2024-26). Two good years.
- A coin book from 42 facts without taker buying, chosen each January: 12.1% a year, Sharpe 0.79, 0.77 daily correlation with the flow grid.
- Sizing the Flow Book by market calm: the 2022-26 pattern (Sharpe 3.6 in calm, 1.4 in wild markets) was the other way round in 2020-21 (0.5 and 1.9), and no other hedged coin book shares it.
- Timing bitcoin or the 100 most traded coins from market-wide taker buying, crowd, funding, premium, open interest, breadth or volume: 240 rules, January choice -0.5 to 1.1% a year.
- Replacing the Flow Book with a mix of other coin books: 14.4 to 17.7% planned at a 36 to 38% bad case, no clear gain over spreading its money (15.4% at 33.4%).
- Flow and Backup netted in one coin account: 82.9% a year and Sharpe 3.03 in the test, but the plan loses 1.9 points at 2x, because the worst prices of 10 October 2025 cost 45%.
- Trend book and ML Book inside the Backup Book: the worst-price loss of 10 October 2025 rises from 29-38% to 50%, and the plan loses 1.4 to 1.6 points at 2x.

## fda_small
- Shorting refusals (complete response letters): 156 first mentions outside earnings releases gain 3.5% over XBI in 21 sessions (t 1.4); after an opening 10%+ lower they gain 9% in 10 sessions (36 cases)
- Shorting share sales of small drug companies: 424B5 -5 to -17% a year, 424B3 -3 to 0.3%, S-1 0.2 to 2.5% with only 181 tradable cases (gross fall after an S-1 is 12% in 21 sessions, but the model fee averages 51%)
- Share-sale filing (424B) as a do-not-hold flag for Filing Drift: its drug purchases with a 424B5 in the last 63 sessions earn 5.3% in 21 sessions, its other drug purchases 4.0% (111 of 3,777 purchases flagged)
- Bad-news flag for Filing Drift: 0.0% against 4.2% in 21 sessions, but it hits only 14 of 3,777 purchases
- The bad-news morning outside drugs: -2.4% in 21 sessions (t -0.8, 204 cases) after an opening 20%+ lower
- The bad-news morning at drug companies over $2bn: +2.5% in 21 sessions (t 1.1, 129 cases)
- Entering the bad-news short at the first close instead of the opening: 1.7% a year against 5.4%, loses at double costs
- Ranking 2,097 bad mornings with a ridge refitted each January: 7.5% a year against 9.2% for the plain rule since 2014
- Fading drug stocks that open 15 to 80% higher: -6.8 to 1.3% a year, worst trades -200 to -420%
- Any 8-K with approval wording (supplements, generics, partners): -2.9% in 21 sessions; its $20-300m book makes 1.4% a year and loses at double costs

## night_overlays
- Report Week hedged on top of the US Desk: -1.6 / -1.2 points. Most of its 8.4% a year over bills is the first day, open to close, which the desk already earns.
- Keeping the desk's Report Day picks 3 to 21 sessions on margin: +2.1% a year on the desk since 2022, Sharpe 0.3, 0.1% at double costs; in the account -1.5 / -1.1 points (half SPY, half IWM hedge).
- Overlooked Results at full size and table costs: +0.1 / +0.5 points, -2.0 / -1.9 at 2x costs; the day half shrinks to 68% of its size.
- US Desk with larger lots: 1.25 times +0.9 / +1.2, 1.5 times +1.0 / +1.4, 2x costs +0.2 to +0.4, tested gain not different from zero; with 100% margin on small companies 1.5 times costs -1.3 / -0.9. Plain leverage.
- Overnight Auction Pairs at a quarter: +0.7 / +1.1 planned, -2.8 / -2.6 at double costs, tested -1.1 / -0.7, worst night -18.8% before scaling.
- Snapback Shield hedged with SPY and HYG: 4.1% a year over bills since 2016, fall 29%, 0.1% at double costs; a third of the US money adds -1.2 / -0.9. Winter Shield and Discount Snapback were not run: same bet by their review.
- QQQ from close to open after late selling: +1.5 / +1.8 planned, but -2.5 (t -2.8) / -1.2 tested; without March 2020 the plan falls to +0.7 / +1.1.
- QQQ long every night: -3.0 / -2.6 points.
- Echo Book as a night overlay: it buys at 09:30 and is flat at 16:00, so it uses day margin, not night margin. Left to lab day_overlays, not tested here.
- All 72 Overlooked versions in one purse at half size: +0.4 / +0.8 against +0.9 / +1.3 for the January pick of five.

## flow_alarm
- The signal's rank correlation as a faster alarm: yearly evidence 1.84 to 1.94 against 2.44 for profit after costs; alone it needs 542 days in the middle to see a death, profit 340. Together they save 8 days.
- Taking market, momentum, swings, size and funding out of the returns to see death sooner: distance between alive and dead 2.78 a year becomes 2.26 to 2.85.
- The other flow books as a signal: evidence 1.07 a year from Flow alone, 1.36 from seven coin books when all die together. After Flow's worst 24 days its next month made Sharpe 2.4 (all days 2.1), and 2.5 when the others fell too, about 14 cases.
- Cost against gross profit: over 365 days it is the same rule as a losing year, 273 days to act. Flow's costs ate 17, 10, 8, 8 and 12% of gross profit in 2022 to 2026.
- Sharpe of the last 180 days under -0.5: fastest (154 days) but stops a living book at its planned return in 46% of first years; -0.5 points a year when nothing dies.
- CUSUM at 2: 245 days, and in the six-book account with freed money spread over the others, coins 2x, -2.4 / -0.6 / +0.4 / +1.0 points at 0 / 10 / 20 / 30% deaths.
- Bayes chance of death over 45%, money in bills, coins 2x: -1.1 / +1.3 / +2.9 / +4.0 points at 0 / 10 / 20 / 30% deaths; no better than a plain fall limit and harder to explain.
- A stopping line for each book from its own break-even chance: -3.6 points at coins 2x when nothing dies, +5.2 at 30% deaths; it leaves living books out 62% of the time.
- Spreading a stopped book's money over the other books: -1.0 / +0.7 / +1.7 / +2.0 against 0.0 / +1.6 / +2.6 / +3.3 with bills (coins 2x), because the rest gets too concentrated.
- A bad stretch as a warning in real books: no such effect in coin books; Jakarta books do about 0.7 Sharpe worse in the next 21 days but stay positive (+0.5).

## day_overlays
- Day half's rule on nine funds never read before (half-hour bars, 2023 or 2024 to 24 Dec 2026), net a year: IWM -2.9%, TLT -2.8, USO -11.6, XLF -7.1, XLE -7.0, EEM -3.7, SLV -6.9, HYG -5.9, FXI -11.2. None above zero, so there is nothing to average. The same code gives QQQ Sharpe 2.03 and SPY 1.96.
- Opening Auction Pairs as all 18 versions in one $37,000 account: Sharpe 0.98, -0.48 at double costs; the 35-cent smallest commission takes 3 bps a day.
- Day picks without a cap on one name: with vanished companies in, Sharpe 0.70, one day of -36 to -42% (UGRO short, 25 March 2026).
- Day picks on Nasdaq and vanished names only, 4% cap: Sharpe 0.83, +1.9 planned points steady and -0.5 at double costs. The all-US form is better.
- Night twin (Overnight Auction Pairs, few picks): Sharpe 1.45 over 2015-26 but 0.91 since 2022 and 0.39 at double costs, -7.7% in the last 250 sessions; +2.7 planned points, -0.3 at double costs.
- A bigger day half on the free margin: 1.5x adds +0.5 / +0.6 / 0.0 planned points, 2x +0.9 / +0.9 / +0.2, tested gain about 0.
- Open-to-close bets across 23 US funds on daily bars (gap fade, day habit, night habit, yesterday's day): best +3.4 bp a day gross in 2022-26 after -6.1 in 2006-14; four crossings cost more.
