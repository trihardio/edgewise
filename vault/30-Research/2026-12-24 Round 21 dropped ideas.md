---
type: research
status: done
tags: [research, crypto, idx, us, asia, macro, round-21]
source: claude
updated: 2026-12-24
---

# Round 21: the 166 ideas that were dropped

Each lab's own list, one line an idea, with the number that ended it. Nobody rebuilt these numbers; only the winners were reviewed
([[2026-12-24 Strategies round 21]]). 95,698 versions were tried in all. Code and notes of a lab: `scripts/research/round21/<lab>/`. Retry an idea when the data, the use or
the market is really different.

## calendar_money
- Country funds in the first 15 sessions of a quarter (29 funds, rolling best 10): 6.1% a year, Sharpe 0.87, but 5.6% of random 15-session windows did better on the equal-weight basket. Beside the clock they do no better on Sharpe than holding 25% SPY all year (1.01 against 1.08).
- Clock plus quarter funds in one account (returns_date_account.csv): 13.2% a year 2010-26, worst fall 16.3%. Not claimed, because the extra return is stock exposure and not the date.
- Last year's worst country funds bought in January: -0.7% against the average fund, t -1.2, 29 years.
- Gold and silver around long auctions: gold 4.3% a year rolling and 1.7% at 2x costs, with 11-16% of random calendars better; silver 5.4% a year with a 36.5% fall.
- Option expiry: the S&P dip on the session after expiry was -0.2% (t -4.3) until 2012 and has been about zero since 2013.
- VIX settlement: SVXY in the 4 sessions to settlement +2.6% in 2013-19, -0.4% since 2020; the sign flips.
- MSCI quarterly review days on country funds: t below 3 in every window, no steady sign.
- Russell reconstitution, IWM less SPY: +0.4% in the 6 sessions to the day, t 1.6, 27 events.
- Japan's March and September record dates, EWJ less EFA: +0.6% in 2013-19, -0.65% since 2020.
- Ramadan and the 10 sessions before and after it (Turkey, Indonesia, Malaysia, Gulf funds): no t above 2.4 over the full sample, signs flip between periods.
- Tax days in the US, UK, Australia, India and Japan, and US corporate tax days: best is UK funds 6-20 April +1.2%, t 2.4, and only +0.3% before 2013.
- Month-end dollar hedging flow (sell dollars when US stocks led): t 2 to 4 over the full sample, gone since 2020 (-0.03% to -0.06% on the last day).
- Commodity-index new-year rebalance (long last year's losers, short winners): -0.33% in January sessions 5-9, t -1.1, 22 years.
- SPY dividend payment dates and Treasury coupon settlement days: no window with a full-sample t above 1.9.
- Calendar machine that learns every session of the month in 9 market groups: Sharpe -0.12 over cash after costs; only bonds (0.33) and emerging markets (0.11) beat the 95th percentile of random calendars.
- Picking one bond window a year without auction dates: 3.8% a year, worst fall 28%.

## calm_coins
- Plain calm fifth against wild fifth, shorts held as sold: -14.2% a year, Sharpe -0.26, worst fall 82% (100 coins, 90-day wildness, July 2020 to December 2026). With 200 coins one short (RAVE, April 2026) took 67% of the account and 2026 ended at -99%.
- The same with stops, wider short side, funding filter, 14 or 28 days, chosen yearly from 200 versions: -2% to -8% a year in 2022-26. 43 of 200 versions made money.
- Cutting shorts back at 1.5x their size: -1.5% a year. Stop at +100%: -0.2%. Skipping coins whose shorts pay funding: -13.7%, no better than plain.
- Short the whole market instead of single wild coins: +5.4% a year, Sharpe 0.41, fall 31% (90-day wildness, not chosen from the past).
- Calm coins alone against bitcoin: +3.3% a year, Sharpe 0.26; 2021 made it (+137%), five of the other six calendar years lost.
- Running it only in bear markets (bitcoin under its 200-day average): average Sharpe -0.70 without a stop, -0.95 with one, in 2022-26. Wild shorts pay about 16% a year in funding there.
- Running it only when the spread itself paid lately: Sharpe 0.47 to 0.90 on perps with 180-day wildness, but -8.3% to +3.0% a year on 2017-20 BTC pairs.
- Fresh month, 1 to 22 December 2026: plain calm minus wild lost 0.4% to 3.1%.
- Calmness as a veto in Flow Book v2: no wild shorts -6.3% a year at equal risk, no wild longs -4.0%, neither -9.8%. Worse than 98% to 100% of 40 random vetoes.
- Calmness as a veto in Winner Picker: no wild longs -7.5% a year, no wild shorts -3.1%, neither -10.3%.
- Calmness as a veto in Big Money Lean: no wild shorts -5.6% a year, no wild longs -9.1%, neither -15.4%.
- Winner Picker's hedge leaning on wild coins: +2.5% a year (t 1.4) with hindsight, +0.1% (t 0.2) when chosen yearly with 1% memecoin costs.

## coin_calendar
- Calendar events of 37 kinds (AMA, conference, mainnet, airdrop, burn, partnership and others), before, on and after the day, long and short: 450 versions, rolling 2022-26 +0.3% a year for the best setting and -1.4% for the best five
- Listing on one more exchange, short: -3.0% in a week against the average coin (t -5.4, 3,825 coin days), but as a book 11.1% a year, Sharpe 0.47, fall 54%, 4.0% at doubled costs and -14.5% in 2026
- Coins with busy calendars against quiet ones: 112 versions, median Sharpe -0.94, rolling -9.7% a year
- Snapshot.org governance votes: 19,442 proposals on 98 coins; +0.5% in 168 h after any vote (t 2.5), and nothing usable after buyback votes (141 to 145 events)
- Weekly hours of reward tokens (Curve-type epochs, Injective burn auction): 5,376 cells, best min |t| 3.1, and Thursday 00:00 UTC changes sign between the halves in most of them
- Kick-off short on perpetuals instead of borrowed spot (AS Roma, Santos, Alpine): +0.05% net in 6 h over 250 events (t 0.6); the 0.3% gross move equals the cost
- OG fan token around 415 OG Dota 2 match days: -0.10% in 6 h (t -0.7)
- Chiliz after nights with two or more of ten clubs in the Champions League: -0.37% net in 6 h over 84 nights
- AI coins after Nvidia results: -0.6% in 7 days over 21 events (t -0.3); after GTC keynotes -3.3% over 8 (t -1.1)
- Token swap shorted from the 'will support' notice: -1.05% net in 168 h over 106 trades; only the 'completed' notice pays
- Bitget's Telegram channel as another venue for Reopen Fade: 15,568 posts gave one new event

## etf_flows
- Forced end-of-day rebalancing trade on ES and NQ, 2017-26: on the biggest fifth of days NQ moved 3.2 bp further from 15:30 to 16:00 before costs (t 1.4), ES 1.1 bp (t 0.5); overnight reversal -2.4 bp (t -0.5); next-day reversal -31 bp in 2017-21 became +7 bp in 2022-26
- Snapback after the forced trade, 31 markets: only chips (SMH) snap back, +41 bp net a trade since 2017 (t 3.3), but plain big moves do as well (52 bp) and picking the market from earlier years gives -0.2% a year
- Picking sectors, indexes and countries by fund flow, market neutral: Sharpe 0.64 and 0.79 before costs on fund NAVs, but 1.3% a year rolling at real opens and 5 bp a side, -0.3% beyond the market
- Sector timing by flow, long and short: 4.2% a year rolling, nothing beyond the market (t 0.0)
- Least-loved sectors, long only: 11.4% a year rolling, +0.8% beyond equal weight, t 0.6
- All-market flow book with each market's sign learned from earlier years: -1.8% to +1.7% a year, Sharpe at most 0.24
- SVXY held by the same clock: 9.5% a year rolling, but only t 1.2 beyond holding it
- Bitcoin and ether funds faded: eight tries, best t 1.7, 700 to 1,235 days
- Published speculation-sentiment index (Davies 2022): -0.86% next month per step in 2006-19 (t -3.1), -0.52% in 2020-26 (t -0.4)

## filing_drift_2
- Buying on the earnings release (8-K item 2.02, exhibit 99.1), else at the report: 29.3% a year against 29.6% for the report alone (one seed, before the print repair), difference t -0.2. The 37.8% upper bound came from figures the release does not contain.
- Going-concern veto inside Filing Drift: Sharpe 2.14 against 2.10, inside the range of random vetoes (best 2.18); only 39 of 997 picks carry the doubt.
- Report grew by over 25% as a veto on the picks: the band loses 6.2% to IWM in 63 sessions (t -6.3), but the 43 picks with it gained 10.3% (t 1.9).
- New item headings in the report as a warning: -2.0% against IWM in 63 sessions (t -3.2), too small to act on; picks with it still gained 4.9% in 21 sessions.
- Buying one session late at the close: 20.2% a year against 30.0% at the first auction (both before the print repair).

## hourly_miner
- Single hourly facts, 2022-26: mean gross profit per 1.00 of cost is 0.10 at an 8-hour hold, 0.18 at 24 hours and 0.27 at 72 hours. Only 4, 9 and 21 of 109 cells beat their cost, led by slow 7-day taker buying (2.55 at 72 hours).
- Every fact, made neutral to slow taker share, funding and premium (neu4), so only what daily bars cannot see is left: median Sharpe -0.27 after cost, best 0.48.
- Price, volume and clock facts only, no flow, funding or premium (new3): median Sharpe about -0.2 after cost.
- Two sets held 2 to 10 days, on their own (wk89): 12.3% a year, Sharpe 0.97, -10% in 2022, nothing left after round 19's coin books (-1.0% a year).
- Hourly score as a clock for the daily Miner All's trades: best Sharpe 1.68 without it, 1.63 with it.
- Time of day and hour of funding as switches: picked less often than drawn (US hours 0.5, Asia hours 0.6, after funding 0.6 times).
- The six-set version on the 50 most traded coins only: 2.7% a year, Sharpe 0.29.
- Hourly miner as one more book in the equal-risk coin mix: Sharpe 2.71 without it, 2.69 with it.

## idx_fast_strength
- Fast strength as a stand-alone account (fast vote book): 37.3% a year, Sharpe 1.98, fall 19.6%, 25.9% at 2x costs. It survives costs but is weaker than the Vote Book and correlates 0.71 daily with the round 19 Leaders chain, so it is only used as a leg. Series kept in returns_fast_vote_book.csv.
- Tilting the Vote Book's own targets to fast names (10, 20, 40 sessions): 31% to 41% a year at equal risk against 40.6%, although fast wanted names made +2.3% a week in the best state against +0.9% for wanted names that were not fast.
- Fast names bought only with the Vote Book's idle money: Sharpe over bills 1.85 to 1.97 against 2.03, fall 21.6% to 25.1%.
- Waiting for a dip or a not-yet-fast name before buying: 25% to 36% a year against 40.6%.
- Holding sales back while a stock is still fast: fall 20% to 26% against 17.8%, no extra return.
- Moving the fills (day average, close, same-day closing auction as an upper bound): -4.5 to +1 point a year over 2020-26. The day shape is real (+0.43% overnight, +0.41% open to average, -0.38% average to close for fast names in the best state) but too small at this turnover.
- Choosing names by tick size inside the fast list: upper less lower third +0.27% over 20 sessions, t 0.2. One tick a side costs the fast book 9 points a year (46.4% at zero ticks, 37.3% at one).
- Rank or 50-day-average exits for the fast book: median 20% to 28% a year against 33% for a trailing exit.
- Rising value per trade as a filter: +4.7% over 20 sessions inside the fast list (t 1.9, 2020-26 only), but as a wait or a tilt it lowered the Vote Book's Sharpe by 0.05 to 0.23.
- Up-day clock inside single Leaders rules: Sharpe -0.19 to +0.04; inside Neural Rank +0.01.
- Neural Three buying only fast names that closed up: 57.5% against 45.1% on one weekday, but -0.02 to +0.16 Sharpe averaged over five weekdays and two scores.

## idx_reports
- Weekly Report Rank (weekly rank of all liquid stocks on their latest report): 13.1% a year, Sharpe 0.79, fall 29.6% averaged over five start days, 7.4% at 2x costs, alpha t 1.1; price facts alone in the same shapes make 15.1% with Sharpe 1.28. An earlier 23.3% came from one start day and incomplete files.
- Report facts as veto, exit or tilt in the Neural Rank Book: 25 variants, average Sharpe change -0.15, 1 improved, no better than wrong-company vetoes (-0.13).
- Report facts as veto, exit or tilt in 52-week Leaders: 25 variants, average Sharpe change -0.05, 12 improved. The best (growth veto plus exit, lowest 20%) added 0.22 Sharpe, but it is the best of 25.
- Buying good profit surprises alone: best fifth is 3.4% behind the average liquid stock after 60 sessions (t -2.8). The worst fifth is 7.4% behind (t -7.2) but cannot be shorted on IDX.
- Turn from loss to profit: 5.1% behind the average liquid stock after 60 sessions (t -3.8).
- Late filers against their own habit: 3.8% behind after 60 sessions, companies filing early 2.2% behind. Nothing to buy.
- Cash against profit: best fifth 4.2% behind, worst fifth 7.0% behind after 60 sessions.
- Dividend notices (704 since 2023-07): next open to last day with the right earns +0.6% to +1.0% for yields above 4%, about the size of the round trip.

## index_options
- Crypto's rule (sell when implied volatility is high and everything moves as one) on US index options: wrong way round. Sold 4-week SPY straddles, delta-hedged, lose 0.25% of the index a trade in that corner.
- Five Cboe option indexes and their basket, delta-hedged, gated by both keys with a yearly rolling choice (1,008 versions): Sharpe -0.07 on/off and -0.02 as a 21-day ladder since 2006.
- Learner on VIX futures and option indexes (60 versions): basket Sharpe -0.09 to -1.55.
- VIX futures hedged with the S&P, yearly choice (576 versions, hedged and unhedged): hedged Sharpe 0.11, and -0.33 since 2019.
- Selling real SPY quotes at the bid, 2020-26, 9 structures, 190 entry days: gate days beat other days in 9 of 9 structures at 2 weeks, 8 of 9 at 4 weeks and 6 of 9 at 8 weeks, but the 4-week hedged straddle earns only +0.10% of the index a trade, t 1.1.
- Tail hedges with VIXM or a short S&P on the calm book: cost more than they saved. Tested only on the older version with back-filled correlation data, not rerun.

## monthly_sales
- P/E for Taiwan's second board: -2.0 points a year (t -1.0); 27 of 40 random facts did better. Leave tw_sales_tpex as it is.
- Season surprise (month against its own 3-year season): adds nothing once round 20's mix is in.
- Industry surprise: after the mix, rank correlation 0.013 on both boards (t 1.6 and 1.5); top tenth 0.06% a month on the main board (t 0.3), -0.18% on the second (t -0.7).
- Read-through from early reporters to late ones in Taiwan: predicts their sales (score 0.48 to 0.57 by fifth), but the price spread to the entry day is only about 0.1 to 0.5%, below the round-trip cost.
- Taiwanese industry sales on Korean and Japanese stocks: Korea's top tenth +0.59% a month, t 1.7; not enough.
- US companies reporting monthly through 8-K (2,712 events, 30 names): no drift after the first open, 10-day t between -0.6 and 1.4 in the surprise groups read.
- The first jump on Taiwan's sales notices: the top 5% open 2.3% higher before anyone can buy, so it cannot be captured.

## more_venues
- Gate and MEXC as extra short venues for Small-Coin Carry: 15.8 and 15.7% a year (both 15.7) against 15.5 without them; only 0.0 to 0.7 coins a day have a liquid perp there and on none of Binance, Bybit or Hyperliquid. MEXC funding history covers only 2025-26.
- KuCoin as a short venue: not run as a book. A $5,000 order costs 40 bps a side on its busier coins and 300 on thin ones, and it brings 0.1 to 0.7 new coins a day.
- Same coin long on one perp exchange and short on another, five venues: -3.6% a year; three old venues -1.6%; mixed with spot pairs 7.9%, and -11.6% a year in 2025-26.
- Trading the Binance-Bybit gap in cascades: on single trades with 2 to 5 seconds delay, 1% gaps lose 15 to 25 bps a trade; 2% gaps make 41 to 43 bps but on 11 days only (36 coin-days sampled).
- Resting order on one venue hedged on the other in a cascade: -40 to -228 bps a trade after fees, all 16 versions negative.
- Splitting Crash Net's bids over Binance and Bybit: at 3% depth 6,354 bids fill on both, 274 on Binance alone and 158 on Bybit alone; the average fill is not better.
- Loss cap per coin on Big Money Lean (2, 3 or 5% of the account in 30 or 90 days): 48.6 to 52.2% a year against 54.6 without it.
- Gain cap per coin on Big Money Lean (3% in 30 days): 57.2 against 54.6, weekly t 0.25; with the cap chosen from the past 67.9 against 75.7.
- Sizing Big Money Lean by each coin's volatility: 24.5% a year, Sharpe 1.38, against 54.6 and 1.89.
- OKX as a third vote in the paper book (Binance + Gate): chain 63.3 against 62.3, weekly t 0.15.
- OKX-listed filter on the paper book: Sharpe 1.94 against 1.99 without it; 18 of 60 random filters did as well.
- Lean on Binance ranks 101 to 300: Gate +18.9% a year at 0.25% a side but 7.8 at double costs; OKX +4.9 and -3.9.
- Lean on coins Binance never listed, Gate prices: 127 days with a book, t 2.0, negative without its ten best coins.

## one_account
- Netting nine IDX books: +0.18 points a year (cost 7.8% to 7.6%); only 2.4% of trading is one book selling what another buys that morning, and 80% of the money is in stocks two or more books own
- Netting US books (Leveraged Engine A and B, Discount Snapback, Winter Shield, Snapback Shield): +0.03 points a year of a 4.0% cost
- Resting orders on IDX, one tick better than the open, else the close: -2.2 points a year, Sharpe 2.35 to 2.18
- Resting orders for the daily coin books: +0.8 points a year on top of netting with a 5 bp trade-through on small coins, but -0.9 with 20 bp, which turns the whole gain to -0.2. Not proven, paper test only
- No-trade bands on the shared coin account: 0.02% of the account adds about 0.3 points, 0.05% about 0.1 and loses in 2025, 0.1% adds nothing over separate accounts, 0.2% loses about 1.9 against them
- Making every coin trade wait, stops included: -0.9 to -7 points a year against separate accounts
- A better hour for the daily coin books: +0.34 to +0.89 against +0.67 at 00:00 UTC, and the gain shrinks toward 2026 in every case
- Slower daily coin books: every 2 days +0.99, every 3 days +0.46, every 7 days +0.03, against +0.67 daily; not steady by year
- Choosing the way of trading each January from 18 ways: +1.04 with equal money (netting alone 0.64), but +0.27 with t 0.6 at equal-risk weights (netting alone 0.65)
- Dropping coin books each January by their past effect on the Sharpe: 3.40 against 3.56 for keeping all
- Moving Coin Rotation to perps to net it as a 12th book: 0.07 points a year
- IDX no-trade bands, half-size days, and holding sales back 1 to 5 days: Sharpe lower than plain netting in every row
- Refusing IDX purchases where a tick is over 0.4% to 1.1% of the price: Sharpe 1.69 to 2.24 against 2.16 with nothing refused, and close to the best of 8 random refusals

## physical_weekly
- Who buys the grain: number of buyers Sharpe 0.1-0.2, new buyers -0.2 (inspections) and 0 (sales), fewer cancellations -0.4, sales to unknown buyers 0.1-0.2
- Barge tons 0, New Orleans barge unloads -0.1 to -0.2, Gulf ships waiting about 0.2, railcar premiums 0.1-0.2, barge freight 0.1-0.6 (one good version)
- Calendar spreads on grain flow: 0.56 before costs, 0.36 after, 0.15 at 2x, about 0 since 2010
- Sizing grain flow by the futures curve: agreeing beats disagreeing in 6 of 6 definitions, but it adds only 0.65% a year, t 1.2
- Crop progress and condition as printed, 1995 on: -0.46 to 0.35
- Broiler hatchery eggs and chicks to PPC, TSN, meal, corn, hogs and cattle: -0.3 to 0.2
- Reefer truck rates and shortages, 2000 on, to truckers and food makers: -0.6 to 0.2
- Rail carloads 2017 on to rails, coal, steel, fertilizer, chemicals, oil, copper, gas, corn: -0.7 to 0.7, no pattern
- Ethanol stocks 2010 on to corn, gasoline and producers: 0.05 to 0.4, thin
- Oil rig counts Dec 2016 on: falling rigs to gas -0.45 to -0.86, to crude -0.09 to -0.51, rising rigs to service shares 0.1-0.3
- EIA first prints Dec 2016 on, 22 versions: mostly -0.6 to 0.5; distillate stocks 13 weeks 0.90 on under five years, one of 22
- Cash grain prices against the port or the future: -0.2 to 0.4
- Grain flow to grain traders, barges, rails, meat makers and ethanol makers: -0.4 to 0.4
- Round 20's gas and share leads added to Grain Flow: 0.77 over 1998-2026, 0.0 since 2023

## reachable_asia
- Australia, same score book with dead names in, 2000-2020: rolling chain -0.7% a year, best fixed version 2.0%
- Sydney tax-loss dates with dead names in: June losers held 20 days +2.5% net, t 1.1, up in 15 of 22 years. Round 20's t 4.2 needed today's names
- Hong Kong buyback reports as events (46,391 reports): first report in 90 days +0.7% in 20 days, -0.4% in 60. Companies buying over 25% of a day's trading lag by 1.2% in 20 days, t -4.1 (possible veto)
- Singapore new listings: bought on day 5 and held 20 days -4.5% net, held 60 days -5.1%, 936 listings
- Australia new listings: held 60 days +8.3% net on average but median -0.7%, t by year against the list 0.8
- Singapore dividend run-up, 10 sessions before the ex-day: +0.3% net, against the list 0.6, 0.3 and -0.1 by third. Buying on the declaration and holding 5 days -1.4%

## slow_money
- More than the S&P 500 with half its fall, by borrowing: up to 2x made 11.4% a year against 11.3%, but fell 29.5%, over the 27.6% limit, and that is on month end, the luckiest of six decision days. In rupiah up to 2x: 13.5% with a 38.0% fall.
- Letting the January rule choose freely among 2,160 to 2,688 1x mixes: 9.7% to 9.8% a year with falls of 24% to 26%, weaker than one fixed committee on the same days (10.7%).
- Breadth of 49 US industries as a second dial for stocks: average Sharpe 0.60 against 0.64 without it.
- Tilt to the strongest asset of the past year: average Sharpe 0.62 with and without it.
- Industry momentum as the stock part: top 10 made 18.4% a year in 1980-2003 (S&P 12.0%), but 9.9% in 2004-14 (7.9%) with a slightly larger fall and 13.4% in 2015-26 (13.5%).
- IDX dividend baskets on their own: ahead of IHSG in 2020-26, but only about 1% to 7% a year with falls of 43% to 46%, no better than rupiah bills.
- Trend dial in the rupiah account: 13.8% a year with a 21.1% fall against 14.6% and 29.1% without it; 32% of time shifts made more, though none of 126 fell less.
- IHSG in place of the dividend basket in the rupiah account: 12.4% with a 28.7% fall against 13.1% and 24.6%.

## vetoes
- Team and fund sell posts as a coin veto: Flow -3.2 a year (0% of twins worse), Winner Picker -0.6; Big Money Lean +0.9 and Rotation +0.6 are noise
- The full coin list of the mission (posts, borrow, unlocks 14 days): t -0.6 over five books
- Strongest-coin rotation with the coin list: +0.1 a year with the fixed list, -0.5 with the yearly choice
- Yearly choice of coin flags from all single flags: Flow -4.6, Rotation -4.5, Picker -2.0 a year; Lean +3.0 and ML Book +1.1
- Binance watch list or delist notice as a coin veto: Picker -2.3 a year each, Lean -2.3 for the watch list
- MSCI deletions on IDX: only 4 cases in six years inside the nine books
- IDX monitoring board and letters X, L, M: board +0.5 points a killed trade against +5.8 for random kills; letter M never hit a holding
- Director sales on IDX as news about the stock: +3.6% against +3.3% for look-alike stocks (136 cases, t 0.1)
- Paper-seller filings before Insider Scorecard: -0.7 a year, flagged trades earn +1.7% against +1.3% for the rest
- Paper-seller filings and 8-K material weakness before Filing Drift: -0.8 and -1.9 a year
- Share-sale filings (3.02, form D, S-1, S-3, 424B) before Filing Drift: 19.9 to 21.9 a year, but +15.7 points of it is 2022, and a yearly choice of vetoes loses 4.1 a year
- Rights sales as a veto for Discount Snapback: -1.7 to -3.3 a year; other dates for the same funds do as well

## wildcard
- Daily high-temperature markets with the official NBM forecast: log loss 1.82 against 1.16 for the quote at 09 UTC on 196 city-days; bets lose up to 7c
- Weather quote + forecast + yesterday's miss + last change: best t 0.7 on 616 city-days once a look-ahead was fixed; every price bucket is fair within the spread
- 15-minute Bitcoin markets with a volatility model: worse than the quote at every minute on 715 markets
- 15-minute Bitcoin markets, quote + Binance bars, rolling monthly choice: 345 bets, +0.8c a bet, account -8.7%, worst fall 44%. The reversal (54.2% up after 3 downs, 46.6% after 3 ups, 30,765 markets) is already in the quote
- Own forecast of the petrol print from its past and petrol futures (correlation 0.8 with the change): loses about 3c to 6c a bet at the early hours against the quote
- Blind buying in petrol markets: YES at 35-88c loses 8c to 23c a bet at every hour; NO at 12-65c makes about zero
- Petrol weights on diesel alone, ten settings: +4.8% in five months, -2.9% without its best month
