---
type: research
status: done
tags: [research, crypto, idx, us, asia, macro, on-chain, round-20]
source: claude
updated: 2026-12-24
---

# Round 20: the 216 ideas that were dropped

Each lab's own list, one line an idea, with the number that ended it. Nobody rebuilt these numbers; only the winners were reviewed ([[2026-12-23 Strategies round 20]]).
Code and notes of a lab: `scripts/research/round20/<lab>/`. Retry an idea when the data, the use or the market is really different.

## alpha_miner
- IDX formulas scored one by one, 14,000 random, 2010-2026: Sharpe 1.4 to 2.1 before costs, about -0.7 after costs for the best 10 to 200, up in 4 to 6 of 17 years.
- IDX formula votes as one long-only account: +8 to +10% a year with falls of 42 to 70%. Random picks traded the same way lost 2 to 4% a year, so the votes hold some information, but the IDX Vote Book makes 43%.
- IDX formulas that may hold cash, 10,000 random: +5.4% a year plus interest on idle money, fall 15%. Fewer names: 4 to 14% a year with falls of 21 to 67%, and little since 2022.
- Evolution (4 generations of 500 bred formulas a year): average Sharpe 1.47 against 1.59 for plain random search over 5 bags. It fits the past harder and earns less later.
- A bigger single search: 12,000 formulas were no better than 3,000 (Sharpe 1.4-1.9 for both sizes). Averaging separate searches helped instead.
- Only the last two years of history for picking: Sharpe 1.1 to 1.55 against 1.8 to 2.0 on all history. Picking monthly or quarterly instead of yearly: no difference.
- Concentrated crypto book, 5 coins a side of the top 150: +43 to +56% a year but Sharpe 1.0 and falls of 38 to 42%. The wide book at 2x beats it (+70%, fall 17%).
- Neutral to flow and funding with the full data menu (3neu): Sharpe 0.5 to 1.2, lost money in 2025 in several settings.

## asia_stocks
- Korea, yearly refitted score on 41 price facts: 5.4% a year over 2011-2026 with a 57% fall (average stock -2.2%). It predicts the losers, and those cannot be shorted.
- Japan, the same score: 3.7% a year over 2018-2026 against 5.8% for the average stock.
- Vietnam, the same score: 14.8% a year over 2014-2026, but 7.1% without 2021 and 3.6% on stocks trading over 20bn dong a day. No broker access found.
- Korea top 200 and Japan top 300 by size: no single fact was strong enough to build on (largest t 3.8 and 2.9).
- Korean SPAC floor near the 2,000 won issue price: 0.3-3.5% a year, about cash.
- Korean preferred against common shares: switching cost 0 to 9% a year in all 16 versions.
- Buying Korean 8% jumps, limit-ups, returns from a halt: about -5% to -16% after 60 days, costs in, in all three periods. New listings lost in two of three.
- Korea, quiet stock at its first year high in 60 days: average 60-day trade +1.1% to +6.6% in every period, but as a book the yearly choice made 5.6% a year with a 56% fall.
- Japan, buying after a 40% fall in 60 days: average 20-day trade +2.0% to +5.9% after costs in all periods, but it came on a few crash days; by day t was 0.1, -2.3 and -4.5.
- Holiday, month-turn and year-end habits of 10 Asian indices: yearly choice 2.2% a year.
- Foreign and local-fund net buying in Taiwan: t under 2 alone, no gain when added to the sales score.
- Quarterly earnings surprise and margins in Taiwan: earnings surprise t 2.3 (main) and 0.8 (TPEx), no gain when added to the sales score.
- 1.5x leverage on the main-board book: 28.5% a year but a 77% fall and a 55% chance of losing half within five years. The broker offers no margin on Taiwan stocks.

## attention
- Attention jump before price, coins (Wikipedia): gross Sharpe about 1.1, 0.4 after costs, loses in 2026
- Attention jump before price, US large caps: 2-3% a year before costs; long-short net Sharpe 0.36, 0.1 in the second half
- Views as a clock for BTC, ETH and alts: rolling Sharpe -0.07, -0.44, -0.19
- Selling winners at peak attention: better in only 8 of 32 IDX books and 0 of 9 coin books
- Short filter, coins: 120 versions, median Sharpe about -0.2, rolling best five 4.8% a year
- Short filter, US: losers nobody reads fall most, not the watched ones; long read winners and short unread winners makes 2.7% a year, Sharpe 0.28 after costs
- GDELT news volume per US company as the filter: +0.8% a year over all winners, beats luck in 75% of 40 draws; rising tone costs 2.1% a year
- Hacker News mentions of US companies as the filter: +0.4% a year, difference Sharpe 0.11
- Korea replication, 579 stocks with an article, 2016-26: rolling 1.9% a year against 3.8% for random picks
- IDX 2008-13 replication with the old page counts: Sharpe 0.56 against 0.56 +- 0.22 with another stock's attention
- SPY clock on crisis articles: the effect was the school calendar; a placebo of wheat and coffee articles did the same
- Country ETFs by GDELT tone, conflict and attention: rolling Sharpe -0.42
- US company website traffic (Umbrella DNS rank): net Sharpe 0.2 or less
- GitHub activity and DNS traffic for coins: 288 versions, median Sharpe -0.05, rolling -0.2
- Attention breadth as the IHSG switch: median Sharpe 0.13 to 0.67 against 0.80 for price breadth
- Coins with an article against coins without: rolling 4.1% a year, random articles did better in 69% of draws
- US price jumps without news or attention: 10-50 bp afterwards, under cost
- Hedging the joint book with BTC and SPY: Sharpe falls from 1.27 to 0.90; a SPY 200-day switch on US winners: 0.84 to 0.65

## carry
- Dated futures against spot (Binance quarterlies on BTC, ETH, SOL, XRP, 48 versions): from 0.4 under to 2.5 over T-bills a year, with falls of 2 to 22% on the way
- Perp against perp across Binance, Bybit and Hyperliquid: 0.4 to 6.8 over T-bills in the better settings, falls of 7 to 30%, and a loss in 2026
- BTC, ETH and SOL carry, plain or with staked coins: about 6 over T-bills since 2021, but about cash in 2025-26 (roughly 6 and 4 a year)
- Stock and commodity perps, short Hyperliquid and long Binance, 26 names, 316 days: 4.4 a year under T-bills
- OKX as a fourth short venue: 12.4 to 14.1 over T-bills against 13.5 to 14.3 with three venues, so nothing gained
- Ridge and boosting models of future funding: no better than the 7 to 14-day mean (8.1 to 8.4 over T-bills for the pair model on Binance spot, against 9.7 to 10.3 for the simple mean)
- Margin of one tenth instead of one third: about -30% a year, from forced closes
- Reverse carry with the legs on two exchanges: 30% a year in 2025-26 before measured slippage, 12.8% at 2x costs, because forced closes eat it; one OKX account is the better form
- Main and reverse book sharing one queue: 48.8% a year at $20,000 with a 6% fall, worse than reverse alone (53.9%) at the same older cost setting; a fixed 60/40 split works better (48.9% at the measured costs, 1.3% fall)

## crypto_regime
- Learned on/off and sizing per book from 18 market facts (30 versions, refit each January): Sharpe 2.0 to 3.4 against 3.54 for equal risk. The yearly chooser picked equal risk every time.
- Book momentum, or betting against it (15 versions): Sharpe 2.1 to 3.2 against 3.54.
- Tilts with the reason written first (listings feed Listing Short, breadth feeds Rotation, and so on): Sharpe 3.35, gain -0.19 (5% to 95%: -0.40 to +0.04).
- Sizing the whole mix by one fact (56 looks): best 3.41 against 3.54. A milder version, smaller when coins move as one: 3.57, no real gain.
- Riding market-wide up spikes with the alt basket (480 versions): rolling 2022-26 Sharpe 0.0 to 0.3, about -50% in 2022 at 1x.
- Strongest against weakest coins after an up spike (60 versions): +0.9% in 72 hours before costs, positive in all 7 years, but the hour-strength versions printed lose 8 to 28% a year after costs.
- Illiquid minus liquid coins switched by the state: Sharpe 3.49 in the state to 2023 and 0.72 after, but no sign switch in fresh 2018-20 data on 235 ALT/BTC pairs.
- Buying alt drops when coins move as one: Sharpe 1.19 and 2.01 in the two halves, then -0.11 in fresh 2018-20 data.
- Best complement built yearly from 70 plain books (16 versions): Sharpe -0.1 to -0.9 out of sample, worse when trained on as-one days.
- Nasdaq, yen and euro leading crypto (54 looks): mostly 1 to 8 bp over 1 to 4 hours in 2020-23, under cost, and nothing usable in 2024-26.
- Short alts, long bitcoin with alt-season brakes, 2018 on (29 versions): rolling 2021-26 4.1% a year, Sharpe 0.38, 2026 -24%.
- Both keys on the whole round 19 options book: Sharpe 0.98 to 1.21, worst fall 21% to 15%. It is the same bet (correlation 0.81), with a 16% chance the gain is nothing, and choosing the gate each January gives 1.06 against 1.04. An upgrade idea, not a new book.

## idx_improve
- Figures below are return a year per point of worst fall, Rp 100m, on fixed Leaders and Neural rules half each. Base: 2.17 without bills, 2.33 with.
- Sizing by low volatility: 1.6 to 1.9 against 2.17. The volatile names carry the profit.
- Sizing by gap risk: half size after 5 or more limit-like falls in 120 days 2.02; half size after a lower-limit lock in the past year 1.92. Skipping only names with 10 or more such falls: 2.27, too small to use.
- Trading only liquid names: over Rp 3bn a day 1.54, over Rp 10bn a day 0.61.
- Trimming when breadth is weak: 1.5 to 2.2. Trimming when IHSG or the equal-weight index is under its average: 1.4 to 1.9.
- Exits on sector breaks: 0.95 (sector under its 50-day average) to 2.00 (sector down 15% in 20 days).
- Gate by the stock's own sector instead of the market: 1.7 to 2.1 against 2.33; market or sector gate at best 2.31.
- Tighter trailing exits when the market is weak: 1.2 to 2.0. Selling after a +50% week: 1.53. Selling after +150% in 60 days: 1.48.
- Fewer names that move together: sector caps 1.65 to 2.13 against 2.17; skipping correlated names 2.2 to 2.3 against 2.33.
- Spreading entries over 2 to 5 daily slices: 2.14 to 2.18 against 2.17, no change. At most one new name a day: 1.80 against 2.33.
- Idle rupiah in dollars 1.90, in gold 1.44, in half gold 1.92, against 2.32 in rupiah bills.
- Short EIDO (US-listed Indonesia fund) as a hedge, with collateral, borrow and transfer costs: 2.60 against 2.59 for holding the same dollars without the short. Sharpe fell from 2.40 to 2.26.
- Buying deep sell-offs with idle money: 25 versions, 9 to 14 episodes, mean trade -7% to +5%, none earned over 2% a year.
- Event book as a third family from January 2025 by a fixed rule: 38.7% a year and a 17.3% fall, against 40.4% and 16.4% without it. It did help over the whole of 2023-07 to 2026, but that start date is hindsight.
- Trend State as a third family: 1.66 to 1.91 against 1.96 to 2.10.
- Round 18's profit book as a third family, from 2021-05: 2.2 to 2.9 against 3.15. Bought with idle money it gave 3.2 to 3.6, but Sharpe fell from 3.03 to 2.8 to 2.9.
- Taking half the vote from voters on a losing streak, and capping the book's own risk: 2.36 and 2.43 on the yearly chain, against 2.50 without either.
- Total foreign flow as a throttle, from 2020-07: 2.6 to 4.2 against 4.48 with no throttle.
- Holding half before exchange closures of 5 days or more: 2.30 against 2.49. The first session back averaged +0.45% (48 cases).

## idx_links
- Laggard after the leader, learned twins: partner up 10-25% in 3-20 days and the stock flat. Excess about 0.0 to +0.7% in most cells over 5-20 sessions, cost 1.6-1.8% a round trip, 2006-26. The mild catch-up (+0.4 to 0.6% in 5 sessions, t about 3) is real but far below cost.
- Laggard behind its own learned peers, whole market: the most lagging tenth went on to lose another 1.0% in 20 sessions (t -3.2). On IDX the leader keeps leading.
- Named business groups (46 groups): group momentum book 29.2% a year against 28.1% for own momentum on the same stocks. Shuffled groups gave about 20 to 31%, so the group adds nothing measurable.
- Learned herds without names: strong stocks in the tightest tenth made +1.8% in 20 sessions against +2.8% for loose ones. The good look of my hand-named groups is probably hindsight.
- Parent and subsidiary catch-up (32 parents): +0.9% in 5 sessions (t 2.7), under cost.
- Group lists a new company (100 IPO events): older members +1.5% in the last 9 sessions before listing (t 2.1), -1.9% in the 20 after. Under cost.
- Disclosure by one company, effect on its sibling or twin: 130 class tests, t-values spread like pure noise (-1.4 to +1.8 at the 5th and 95th percentile).
- Daily world-to-Jakarta model (about 90 markets, refitted yearly): rank correlation 0.015, t 8.8, so real, but the best bucket earned +0.24% against 1.7% cost.
- Large overnight commodity shock into linked names at the next open: excess +1.2 to 2.5% in 10 sessions for palm, coal, nickel, gold and copper (t 2.0 to 3.3), nothing for oil. As accounts, 80 gated versions made -1 to +7% a year with Sharpe at most 0.47, about the same as cash.
- Commodity trend rotation: 20.3% a year, Sharpe 0.99, worst fall 46% with the link; 18.3%, 0.85, 55% on own trend alone. The link's own t-value is 1.9.
- Suppliers and customers (crops, energy, metals, rupiah, 60 and 120 day moves to industries): best fifth +0.10% in 20 sessions (t 0.3); plain industry momentum made +0.81%.
- Link facts in a rank model: helped my weaker rebuilt base (19.6% to 22.6% a year) but lowered round 19's real neural score from 33.4% to 31.6% and 30.0% (12 book shapes), no better than shuffled links. The only useful part was the stock's own lead over its peers, which is momentum again.
- LQ45, IDX30 and IDX80 changes with exact dates, 2020-07 on: after the switch nothing beats the 1.2 to 1.6% cost. Joiners gain +1.5 to 2.9% in the last 5 sessions before it, which includes the announcement.
- Closing price far from the day's average, bought for a rebound: weak closes keep falling (-0.7% next day, 7,266 cases).
- FTSE deletions, same auction trade: -1.8% net a trade, 45 trades, 4 dates.
- Limits of 1 to 3 holdings per sector, industry or business group in the strong-stock book: best +0.11 Sharpe at 10 names, worse at 5. Noise.

## idx_ownership
- Foreign Tide Leaders (foreign flow x momentum, only while foreigners are net buying): rolling 2022-26 19.1% a year, but 2.6% without 2025 and -2.8% at 2x costs without 2025. The same code on 2011-19 gives Sharpe 0.11 against 1.50 on 2020-26. These are the earlier agents' numbers, read from their output and not rerun.
- Quarter Opener plus the tide book on idle days: 30.1% a year for 2022-26, but 10.3% without 2025 and a 32.5% worst fall. The opener alone is steadier.
- Following directors' open-market purchases: purchases beat the market by 6.9% (old filing layout, t 2.0) and 6.5% (new layout, t 2.7) over 60 sessions after costs, but the rolling book made 2.4% a year for 2024-26 with a 35.6% worst fall. 2026 was -29%.
- Director purchases with a market switch, trend filter, first-time buyers or groups of filings: 120 books, rolling best five 10.1% a year, Sharpe 0.60, by year -3, +80, -25. All of the gain is 2025. Three or more filings in 30 days was the worst group, about -7% a year.
- Large-holder purchases and sales (above 5%): no steady sign. Purchases were -2.4% (t -4.1) and -1.6% (t -1.8) against the market after 5 sessions, and unclear by 60.
- Foreign money by sector or subsector: the most-bought third led by 0.44% at most over 20 sessions, t below 2 everywhere.
- KSEI monthly jumps by holder type, broker accounts, and momentum inside ownership groups: signs differ between 2010-19 and 2020-26 (earlier agents' work, not rerun).
- Foreign block sales and index-rebalance dumps: a rebound of 1.5 to 2 points over the market in 20 sessions, below trading cost (earlier agents' work, not rerun).

## idx_regime
- Regime score (breadth, Indonesian yields, rupiah, IHSG trend and volatility) as on/off or sizing switch on the four IDX books: rolling chain 2011-26 22.3% a year, Sharpe 2.02, worst fall 16.9% with off-money in cash; 28.4%, 2.10, 20.8% with SPY and gold. Books alone 30.0%, 2.01, 19.6%. Fixed 60% books plus 40% SPY and gold: 24.4%, 2.28, 14.8% (not a rolling choice).
- 200-day average as switch on the four books: 24.4% a year, Sharpe 1.81, worst fall 23.7%. Breadth 40% on/off: 18.9%, 1.49, 28.0%. Both worse than doing nothing.
- Gate on new buys of the leaders rule, rolling chain: no gate 45.1% a year, Sharpe 1.97, fall 30.6%; breadth 40% 38.9%, 1.98, 30.9%; 200-day 36.8%, 1.97, 29.4%; regime score 31.8%, 1.97, 24.1%. Same Sharpe four times, so a gate only changes how much is invested.
- Regime switch as its own book on ranks 46 to 145 by value traded, real engine, 2009-26: 5.6% a year, Sharpe 0.58, fall 35.1%, 3.3% at double costs. The same stocks held made 9.5%, 0.62, 51.8%. A rougher daily-return version showed 7.9% and passed the WIN tests, but the engine did not confirm it.
- Timing the IHSG, LQ45 or the top 45 names: median of 533 states is below cash. IHSG chain on the score 6.4% a year, Sharpe over cash 0.27, worst fall 29.7%, -25% in 2026.
- Wide baskets of 25 to 50 trend stocks switched by the score: chain 12.7% a year, Sharpe 0.98, worst fall 39.3%, -29% in 2026. The 200-day version lost 15% that year.
- EIDO in New York, long/flat and long/short, 0.1% a side: best Sharpe of 533 states 0.37, median -0.16, early against late rank correlation -0.02.
- Short EIDO as a hedge for the books: Sharpe 2.02 to 2.09 when always on; no switch improved on always on.
- Yearly vote of the best past states: IHSG 0.7% to 3.5% a year against cash at 4.0%. Ridge, pair products and nearest past days: at best equal to holding; forecast correlation with the next 20 days -0.14 to 0.05 on index baskets.
- Buying the rebound after breadth washes out: 288 versions, 6 to 52 events, median t -0.2; the best kind (stocks near their high) made 5.2% in 60 days against 5.3% on random days.
- Veto on new buys when Indonesian yields rise or the rupiah falls: median Sharpe 1.84 with a veto against 1.94 without (leaders rule with its breadth gate).
- Sizing new positions by the score: 38.7% a year, Sharpe 2.13, against 42.4%, 2.02 flat. Too small to act on. Trailing line that moves with the regime: Sharpe 2.07 against 2.14 for a fixed line.
- Foreign-flow gates (exchange data, 2020 on) and follow-through of new highs as gates: median Sharpe 1.77 to 1.90 against 1.93 for breadth 40%.
- Nine Asian country ETFs ranked by their own yields, currency and momentum: best 6.5% a year against 6.1% held. Every long/short version lost money.
- Rupiah 10-year bond trend: at best 5.8% a year, 0.33 Sharpe over cash.
- Parking idle IDX cash in dollars, SPY or gold when the regime is off: best Sharpe 2.21 against 2.26 for a plain rupiah money-market fund.

## insider_crypto
- Smart accounts on GMX (all 25,529 accounts since July 2023 with changes over $10,000, picked on earlier months only): the best 10% by past profit made -3.0 bp a day the next month (t -0.7). Following them: median Sharpe -0.17, rolling +3.2% a year
- Following the whole GMX crowd: leads BTC, ETH and SOL for about 12 hours, Sharpe 1.4 to 1.7 before costs, at most about 0.5 after
- Bitfinex public leaderboard (open profit of about 116 named accounts every 3 hours since 2020, positions worked out from the profit): 270 versions, rolling -3.6% a year
- Bitfinex margin whales on BTC, follow or fade: 216 versions, rolling +5.7% a year with a 38.8% fall
- Short every coin a whale is reported selling (the rule written down as the main one): -1.8% a year on unseen posts. Sell posts that name no team or fund: +0.25% a trade there
- Buying what whales are reported buying: Sharpe about -0.6 on Lookonchain, 7-day trades lose
- First-holder wallets on Ethereum sending tokens to busy addresses: -2.6% in 7 days (t -3.2) on the first coins, +1.0% on 44 fresh coins. Luck. Sends to labelled exchange wallets: +1.3% in 7 days, no fall
- Treasuries losing or gaining their own tokens (DefiLlama, 30 coins, 216 versions): +11.1% a year rolling when both sides are used, but the trades lose without the 5 best coins, and a fall of 28.6%
- Hot coins being sold (up over 20% in 7 days): +6.4% a trade in the design sample, +0.4% on unseen posts
- Fading Binance top traders: median Sharpe -1.76 over 243 versions

## macro_new
- Observed degree days, GFS forecast revisions and growing-region weather: about 0 net, already priced
- US drought to grains: single versions up to 0.40, but -0.01 when chosen by year together with the other crop rules
- USDA WASDE tables and revisions: best 0.25 net over 9 versions
- USDA cold storage to hogs, cattle, butter, cheese, juice and Tyson: right sign before costs, about 0 after; butter 0.5 to 0.9 gross, about -1 net. Best was hogs on pork stocks, 0.52
- Cattle on feed as printed, 1995 on: best 0.12 for both markets, placements over 6 months -0.52
- LME warehouse stocks and nearby tightness, six metals 2008 on: rolling Sharpe -0.14
- Beef and pork export sales on cattle and hogs: -0.02
- EIA petroleum stocks against the season: wrong sign, rolling -0.67
- Central bank moves to shares, bonds, metals and country funds: rolling -0.28
- Rupiah timing: 0.17 rolling against 0.22 for always holding rupiah
- El Nino, crop weather premium, Mississippi river level: about 0
- Economic surprises to currencies and futures: nothing after costs
- Tanker shares as a freight gauge: 0 to -0.40
- Currency book on published country facts (105 versions, 26+ currencies): best 5 chosen by year 0.88, but mostly carry, 1.4% a year at 1x, and 0.29 with a 1% a year swap mark-up. Useful only as a futures-financed add-on: book plus currencies 0.97 at 3.6x gross
- Gas book alone on one account: about 5% a year at 9% volatility, but -21% to -31% in 2017 depending on the version

## onchain
- BTC and ETH timing with 2,528 chain gates (MVRV, addresses, tx, fees, hash rate, exchange flows, stablecoins): BTC rolling Sharpe 1.36 against 1.37 for price-only gates and 1.31 for plain trend; ETH 0.84 to 0.95 against 0.97
- Stablecoin supply growing, on top of trend: BTC 40.1% a year against 44.5% for trend alone, round 19 rotation 56.9% against 67.1%, and the result jumps with the lag
- Dollars arriving at exchanges as a BTC or ETH size dial: the 30-day version made 47% a year, 60 days 12%; the rolling choice made 16% on BTC against 20.5% for plain trend
- Warnings before 10% and 15% falls: best of 115 alarms was right 40% of the time against about 36% expected from luck; selling trend on them cut 44% a year to 17% or less
- Long the coins with the busiest chains, short the quietest (72 coins, 96 versions): median Sharpe -0.20, rolling -5% to -10% a year. The first look's 0.84 came from having only 27 coins loaded
- Rising active addresses as a filter on coin trends: Sharpe 0.85 against 0.36 for falling addresses, but no better than trend alone, and the rolling choice lost 4% to 8% a year since 2022
- Ridge model on 72 coins: price only +5.6% a year, chain figures only -2.1%, both +3.3%
- Which chain ecosystem to own (stablecoins, DEX volume, value locked; 152 logged rows): rolling -7.5% a year since 2022, against +1.4% for all chains with BTC trend
- Coins after an exploit (88 events with prices): no drift after the first day, t below 1
- Crypto stocks (miners, COIN, MSTR) from chain figures: 112 looks, nothing above t 1.8 beyond their BTC beta
- One to three day coin flows in and out of exchanges: Sharpe -1 to -2, eaten by costs
- Fading BITO futures fund flows: +15.5% a year since December 2021, nearly all from 2022, -1.8% at double costs
- ETH ETF flows as a lead for ETH: about 4 to 20 bp a day between up and down days, t below 1 for the plain sign, -11% a year as a book

## statarb
- Coins following their closest relatives (15 nearest by residual correlation, 8-hour grid): +80% a year before costs at 24 hours but 1,074x turnover, so -61% after costs. Slowed down it makes 3% to 5% a year, nearly all from 2020-21.
- Walk-forward ridge on 60 relative-value facts: best taker version 11.7% a year, with 2022, 2025 and 2026 all losing.
- The same ridge score with resting orders 0.5% from the price: +76% a year if a touch fills, +5% if the price must trade 0.1% through, -35% if 0.2% through. The profit was the fill assumption.
- Sector jump, buy the coin that has not moved (267 versions): only 44 made money, and in 2024-26 the 24-hour trade lost 0.8% on average.
- Followers of one coin's jump of 8% to 40%: about +0.2% to +0.5% at 24 hours before costs, faded by 72 hours.
- Long oversold, short overbought coins after a cascade (32 versions): up to +1.4% an event in 2020-21, negative in 2024-25; best average +0.3% an event.
- Buying oversold residuals after a market fall of 7% in a day: +0.2% to +0.45% an event before costs of about 0.3%.
- Twin pairs with 14-day correlation above 0.93: +0.4% to +1.3% a pair after costs, but only 2% to 7% a year on the account, and negative at a 0.90 threshold.
- Low-volatility coins against lottery coins: Sharpe about 1.5 before funding, 0.3 once funding is charged.
- Slow neutral books of carry, peer momentum, low risk and flow: 8% to 12% a year, but 2021 made most of it and 2026 lost.
- Selling spikes with resting orders: about 1% a year with a calm-market filter and -13% without one, because rebounds after crashes fill the wrong orders.
- Crash Net hedged with BTC: 13% to 16% a year against 20% to 24% unhedged, with a bigger worst fall.
- Crash Net on 260 stock, metal and oil perps: -1.1% to 0.0% a fill over all days.

## us_arb
- Announced cash mergers, broken deals in: 4.4% a year of time held, worst 5% of deals -8.1%; buying dips in pinned deals is no better than SPY
- SPACs near trust value, dead ones in: 1.2% to 3.7% a year over 32 versions, bills made 1.5%
- SPAC warrants and rights, dead ones in (1,153 warrants, 126 rights): the median warrant loses 10% to 35% in half a year; the average depends on what a missing last print is worth
- Crypto trusts against their coin: best of 48 versions +1.5% a year
- Share classes, twin listings and bullion trusts: -7% to +2.8% a year after both spreads
- Foreign share classes and holding companies against what they hold: rolling -1.7% a year; owning the cheap leg adds 0.8%
- US-listed foreign shares against the home listing: India -0.1% a year since 2016, Korea 0% to 1%, Taiwan negative
- Preferred shares after moves, dead ones in: rolling 2.4% a year, Sharpe 0.25, fall 46%
- Bond and foreign ETFs against a fund with the same holdings: rolling 1.5% a year, the same as bills; gaps over 1% only in 2008 and March 2020
- US lenders and mortgage REITs against their published net asset value, dead ones in: rolling -4.1% a year over 64 versions; price only 2.9%, Sharpe 0.24
- Shorting a stock before its own tender ends: rolling 5.3%, Sharpe 0.45, and -1.8% at 60% borrow
- Holding a stock through its own tender (238 offers with odd-lot rights): +1.0% over IWM, t 2.4; about $79 an offer on 99 shares sold in the market, about 15 offers a year
- Shorting closed-end funds in a rights sale: the fall is -2.8% in 25 sessions (t -7.1), but the 8-slot book makes 1.9% a year at 5% borrow and 0% at 20%, and part of the fall may be the ex-rights drop a short owes back
- Activist 13D filings on closed-end funds: +0.4% over a year, t 0.8
- London and Sydney funds without net asset values: Sharpe 0.83 against 0.77 and 0.73 against 0.73 for random names
- London tax-year window after stamp duty: +1.3% a window, t 1.0
- Always-on SPY, TLT and HYG hedge on the fund book: 9% a year, Sharpe 0.80; a hedge only in weak credit adds nothing once the beta tilt is there

## us_fundamentals
- Monthly or quarterly ranking of all stocks on 99 facts, long only (ridge, size bands from $50m up, 2014-26): about 6 to 14.5% a year v SPY 13.1%, best alpha over SPY 4.2% with t 0.9. Trees were no better.
- 12 classic mixes (buyback and cash flow, profit and value, surprise and momentum, low accruals, quality dip, R&D and cash, others) x 3 size bands: best single alpha t 1.4; rolling choice 9.9% to 13.8% a year v SPY 14.3%.
- Shorting the 30 worst-ranked $300m+ stocks each month, borrow fee included: alpha over SPY and IWM up to 11.9% a year, t at most 1.8, and 2026 alone gives about +45% to +60% in most 30-name versions. Price facts alone: no alpha.
- Shorting the worst filings, hedged with IWM, with the calibrated borrow fee: rolling chain 0.2% a year, Sharpe 0.07. The low-fee micro-cap slice looked good (Sharpe 1.6) but has only 61 to 62 trades.
- Filing Drift above $300m: $300m-2bn is weaker (first model 14.3% v 27.3% a year, best 1%, 10 slots); above $2bn the best 1% of filings shows no reliable edge (t 0.3 to 1.0).
- Breadth of company accounts as a switch for SPY, alone: rolling 9.8% a year, Sharpe 1.10, worst fall 12%, 16 versions, but only about seven spells out of the market. Kept only for idle money.
- Fewer slots (3 to 10 names) for Filing Drift: 28.7% a year, but Sharpe 1.46 and a 36% fall. Choosing one version by growth: 16.3% with a 70% fall. More return, not better risk.

## us_text
- Shorting the worst 1 to 4% ranked by trees on forms, items, phrases, report structure, tone and price: 4 to 27% a year with the first borrow model, -2 to 10% with the measured one, drawdown 45 to 77%, all 36 versions lose at double costs
- Trees on filing events, no price state: worst 0.5% of filings fell 6.7% v IWM in 63 sessions (t -12.4), but the book makes 3 to 10% a year at the measured fee, 2022 supplies most of it, and it loses at double costs
- 10-K and 10-Q change, length and Loughran-McDonald tone against the company's own report a year earlier: under 1% in 63 sessions at either end (10-Q changed most -0.4%, changed least +0.4%)
- Drift after earnings releases at $300m+, bought at the next open after day 0: 0.0% in 63 sessions over 138,166 releases; raised guidance with a 3 to 8% jump +1.2% (t 1.9)
- Filing stories, one event after another (3,999 kinds, chosen each January): 0.9 to 5.4% a year, Sharpe 0.17 to 0.52, no better than single events
- Market-wide counts of 60 filing types to time IWM or SPY: rolling Sharpe 0.46 and 0.78 against 0.47 and 0.83 for holding
- Late-filing notices alone: -4.8% v IWM in 63 sessions (t -6.7), but the book made 8.5% a year with 2026 at +63%, before the measured borrow fee; IBKR's fee on the 10 recent filers averages 24%
- Trailing regression hedge with IWM and QQQ instead of IWM one to one: Sharpe moves by 0.11 at most (XBI is not in the price data, so it was not tested)

## wildcard
- Pendle fixed yield, dead markets included: rolling 2.5 to 4.0% a year against Treasury bills, worst fall 28% as a picker (600 versions)
- S&P 500/400/600 deletions and additions: nothing above t 1.7 after the change (about 70 cells)
- Fading new ETFs: they lag seasoned funds by only 1.3% a year after beta (t -1.3), less than the borrow fee
- Boros fixed against realised funding: average gap near zero over seven months
- IDX rights and warrants under parity: no free price data for -R and -W codes
- IDX monitoring board and special letters: leaving the board gives nothing; buying the forced selling after entry earns at best t 1.0 of excess and lives on 5 trades. Letter E (negative equity) added: -6.3% to the market in 10 days (t -3.7), useful only as a do-not-hold flag
- 23 kinds of Binance notice, long or short, yearly choice: rolling -10.6% a year (276 versions)
- Binance collateral-ratio cuts and increases: 661 coin events, no move after either
- OKX borrow cost as a signal: coins costing over 100% a year to borrow fall 5.1% in a week, but shorts pay 3.9% funding for it
- BNB against BTC+ETH after free-token notices: +1.0% in 72 h, t 2.2 over 181 notices; too weak
- Copying US Congress trades from the filing day: rolling 15.0% a year against SPY 14.4%, alpha 2.0% (t 0.9); buys do as well as sales
- Treasury auction cycle in TLT: rolling 5.7% a year over cash 2010-26 (Sharpe 0.63) but -2.9% a year since 2022; the rebound after auctions has been gone since 2018
- Shorting listed football clubs around matches: -0.49% a match over 13,669 matches (t -11), but the four that can be shorted (BVB, Juventus, Lazio, Man United) gave +0.85% a trade (t 2.0) and lost money after 2020
- USDT/IDR night price on Indodax: foretells the Jakarta open gap (rank correlation -0.21 on 2,167 days) and nothing after the open, so it cannot be traded
