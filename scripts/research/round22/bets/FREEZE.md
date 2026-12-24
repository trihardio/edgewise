# Frozen before any quote below was read (2026-12-24, about 17:20 local)
**Test A, the round 21 rule, unchanged.** Weights are learned on Bitcoin only, on markets that closed before 2026-11-04 12:00 (bars model per minute, then quote + bars logit), and never refitted.
At minutes 5, 6, 7 after the open, first minute that qualifies: buy YES at the ask when chance - ask - 0.07 ask(1-ask) > 2c, buy NO at 1 - bid when bid - chance - fee > 2c. One bet a market, held to the end.
- A1: Bitcoin markets closing after 2026-12-10 23:30 (round 21 had no bars for them).
- A2: ETH SOL XRP DOGE HYPE ZEC BNB NEAR markets from 2026-11-04 12:00 to 2026-12-24, each coin with its own bars, Bitcoin's weights. No quote of any of them has ever been opened.

Reported: cents a bet at the quote, and at the quote one minute later. Pass = above zero after fee in both, day t above 2 on A2.

**New ideas** are designed on 2026-10-27 to 2026-11-30 and read once on 2026-12-01 to 2026-12-24. Tonight's live order books (from 18:00 local, when Kalshi opens again) are the last test, rule fixed before.

## Second part, frozen 2026-12-24 19:30 local, before any quote file of data/q was opened
Design: markets closing 2026-11-02 to 2026-11-30. Read once: 2026-12-01 to 2026-12-23. Fee 0.07 p(1-p) for takers, none for makers (Kalshi's series record; checked in fees.txt).
- **B, coins together:** quote + own bars + Bitcoin's bars, pooled over nine coins, weights refitted weekly on earlier markets only. Edge 2c, minutes 5 to 7 as in A; other minutes and edges are chosen on November alone.
- **C, price buckets:** for each minute and price bucket, buying YES or NO at the quote. Anything above 1c after fee with day t above 3 in November is read in December.
- **D, resting orders:** join the best bid of the side the model likes at minute k, cancel after one minute. Filled only when a trade prints strictly below the bid (strictly above the ask for the NO side), so a queue place is never assumed.
- **E, coin race:** all five YES asks together below $1 after fees, or all NO asks below $4, at the same minute; and the race priced from the five coins' bars.
- **F, metals, oil, gas, currencies:** the Bitcoin weights of test A, unchanged, on Binance's gold, silver, WTI, copper and gas perps (minutes 5 to 7, edge 2c), from 2026-11-04.
- **G, published numbers:** round 21's frozen petrol law (`law.py`: a miss of the quote against the last move, negative) on jobless claims, airport passengers and Truflation, as written there, no new setting.

## Third part, frozen 2026-12-24 19:55 local, before any December row of the nine coins was read for idea B or E
**"Coin Lean".** Eight coins (ETH SOL XRP DOGE HYPE ZEC BNB NEAR), minutes 3 to 11 after the open. logit(chance) = a lm + b lm(k-7)/4 + c z0 + d z0(k-7)/4 + e br15 4m(1-m) + const; m = middle quote, lm = its logit,
z0 = the coin's own move since the open over its remaining swing, br15 = Bitcoin's last 15 minutes over their usual swing (cut at 4). Ridge 20, refitted every Monday on all earlier weeks since 2 November.
First minute whose chance beats price + fee by the edge: one bet a market, held to the end. Edges 1c, 2c and 3c; main number = 2c.
Second form with bi5 (Bitcoin's taker flow, last 5 minutes) as a sixth term, reported beside it.
Read once on markets closing 2026-12-01 to 2026-12-23: at the quote, a minute later, and 1c worse. **Pass = day t above 2 at 2c and above zero a minute later.**
**Race:** minutes 8 to 13, edge 2c, as in race.py; pass = above zero a minute later with day t above 2 at the quote.
**Same cause elsewhere (no design was done there):** slope of the quote's miss on the market's own last 15 minutes, flat-weighted, in nine metals, energy and S&P series, 4 November to 23 December: should be negative.

## Fourth part, frozen 2026-12-24 20:03 local, before any list or quote of these series was fetched
**H, "YES too dear in number ladders".** Seen in jobless claims (YES 5 to 7c too dear, 47 weeks) and in petrol (round 21). Fresh: every Kalshi series of the categories Economics, Companies, Transportation, Health,
Science and Technology, Entertainment whose markets are "above X" (strike type greater), closed 4 November to 23 December 2026, traded, all strikes of the event closing at the same minute; petrol, diesel, jobless claims,
passengers and Truflation left out. Quote 12 hours before the close (24 and 3 hours beside it), spread at most 10c.
- H1: buy NO at 1 - bid when the middle is 0.20 to 0.80; mean after fee, clustered by day of the close. Pass = above zero with t above 2.
- H2: quote recalibrated, logit = a lm + c, refitted weekly on earlier weeks of all these series, edge 2c, both sides.

## Fifth part, written 2026-12-24 20:05 local, before any of these markets was fetched
Design on markets closing 2 to 30 November, read once on 1 to 23 December.
- **T, slow feeds:** the thin 15-minute series (17 more currencies, four yields, Nasdaq, Dow, coffee, TON, BCH, ADA). "At least" means a flat price pays YES: is that in the quote?
- **S, same number twice:** the fourth 15-minute market of an hour and the hourly ladder (KXBTCD and others) settle on the same average at the same minute; so do the hourly high and low markets against the ladder. Sure gains after fees
  at the same minute's quotes, and touch markets against the chance the ladder implies.

## Sixth part, frozen 2026-12-24 20:12 local, before any quote of the hourly high and low markets was looked at
These series began on 15 December 2026, so there is no November. The chance comes from price bars alone (table learned on Binance minutes 2025-01 to 2026-10, touch_fit.py), no quote is used to fit anything.
**Main number:** Bitcoin high and low markets, 15 to 23 December, any minute 1 to 59, first minute whose chance beats price + fee by 5c, one bet a market, held to the end. Pass = above zero with day t above 2, and above zero a minute later.
Beside it: edges 2c and 10c, high and low apart.

## Seventh part, "TruEV from copper", frozen 2026-12-24 20:36 local
Seen before: the index values against copper's price (truev.txt: copper at 21 to 23 UTC explains the day with correlation 0.96, left-over 0.38% against 1.29%), and round 21's law on these quotes (nothing). **No comparison of copper with a quote has been made.**
Chance of "above K" = normal(ln F - ln K over s). F = last index value moved by copper, palladium and platinum (weights: least squares on earlier days only, 25 days at least) since 22:00 UTC of the last index day; s = left-over of the fit plus copper's own
hourly swing for the hours still to come until 22:00 UTC. Kalshi's quote at the end of each hour, 13 UTC of the day to the close at 04:59 UTC. Buy YES at the ask or NO at 1 - bid at the first hour where chance beats price + fee by 5c; one bet a strike, held to the end.
**Pass = above zero after fee with day t above 2, and above zero when filled at the quote one hour later.** Beside it: edges 2c and 10c, earlier hours.

## Eighth part, "TruEV Early Bird", frozen 2026-12-24 22:30 local (time corrected afterwards from the file times; written in the same command as truev3.py, before truev3.txt existed), before any quote of August or of 1 to 7 September was set against copper
Why it is fresh: every read so far began on 8 September, because the weights needed 25 days of history. Here the weights start from the published recipe instead (copper 0.848; palladium and platinum 0), so August can be priced.
- Weights: ridge towards the recipe with the strength of 20 days, on index days settled before (the last one counts from 15:00 UTC, when Kalshi has settled it). Left-over s0: sqrt((10 x 0.6%^2 + sum of squared misses) / (10 + days)).
- Everything else as in the seventh part: copper up to the end of the hour, value of the day before known from 15 UTC only, until then the value two days back; chance = normal((ln F - ln K) / s).
- **Main number:** index days 5 August to 7 September, hours 1 to 23 UTC of the day, first hour whose chance beats price + fee by 5c, one bet a strike, held to the end. **Pass = above zero after fee with day t above 2 at the quote, and above zero both one hour later and 3c worse.**
- Then the same rule without any change on 8 September to 22 December (already seen with the other weights) and on 23 and 24 December (fresh).
- Beside it: real trades of August where the taker's side had an edge above 5c; hours 1 to 12 and 13 to 23 apart; the swapped-copper luck check (other days' copper paths, 200 draws).

## Ninth part, "State petrol", written 2026-12-24 about 22:34 local (time corrected afterwards from the file times), before any value or quote of these markets was read
New product since 11 November: for 50 states, "will tomorrow's petrol price change by: large drop, small drop, minimal, small rise, large rise" (cuts at -1.5, -0.5, 0.5, 1.5 cents). 9,700 markets that round 21 never saw (its state markets were another product).
Design on events up to 30 November; read once on events of 1 to 24 December. Quotes at the end of each hour from 13:00 UTC of the day before to 04:00 UTC (AAA prints at about 08:00). One bet a market. Anything claimed must be above zero an hour later and 2c worse.

## Tenth part, "State echo", frozen 2026-12-24 22:38 local, after November and before any December quote or value of the state petrol markets was read
November showed: the model from printed changes is far worse than the quotes (dead); quotes give 8 to 10c too much to yesterday's bucket (t -1.4 to -2.2, 9 days), the same lean as national petrol in round 21.
logit(chance) = a lm + b same 4m(1-m) + c; same = 1 when the bucket is yesterday's bucket of that state. Fit on all earlier event days (weights refitted daily, ridge 5, starting with November), hour groups 1 to 4 and 5 to 15 fitted apart.
**Main number:** events of 1 to 24 December, hours 1 to 4 after the open, first hour whose chance beats price + fee by 3c, one bet a market, held to the print. **Pass = above zero after fee with day t above 2, and above zero an hour later and 2c worse.**
Beside it: edge 6c; hours 5 to 15; buying NO on yesterday's bucket at the first two-sided quote; the slope of the miss on "same".

## Eleventh part, "TruEV before August", frozen 2026-12-24 22:41 local, before any quote of these days was fetched
settle.py showed that Kalshi has listed TruEV since April 2026: every index day before 3 August is unseen (no value, no quote opened here; only settling hours).
**The rule of part eight without any change** (recipe weights, ridge, 5c, hours 1 to 23 UTC, first hour that qualifies, one bet a strike): all index days from the third listed day to 31 July 2026.
One correction that can only hurt: the value of the day before counts from 15 UTC **or from the hour Kalshi really settled it, whichever is later** (a few days settled later; truev_settle.csv). The same correction is then applied to August to December.
**Pass = above zero after fee with day t above 2 at the quote, and above zero 3c worse and an hour later.** Copper: Yahoo HG=F hourly, fetched again with two years of history.

## Twelfth part, "Hourly metals and oil ladders", frozen 2026-12-24 22:53 local, before any quote of them was fetched
Kalshi's hourly ladders for palladium, platinum, silver, gold and WTI (KXPALLADIUMH and so on, about 800 hours each since 4 November). Strikes within 3 usual hourly swings of the last hour's settled price (known at the open).
Price now = last hour's settled value x Binance perp now / perp at that settling minute. Chance = normal((ln price - ln strike) / s), s = swing a minute (half last hour, half last day, as in lib.feats) x root of the minutes left. Nothing is fitted.
**Main number:** palladium and platinum together, minutes 5 to 50, first minute whose chance beats price + fee by 5c, one bet a strike, held to the end. **Pass = above zero with day t above 2 at the quote, and above zero one minute and five minutes later.** Beside it: the other three, edges 3c and 10c.

## Thirteenth part, "SOFR tomorrow", frozen 2026-12-24 23:37 local, before any quote of KXSOFRD was looked at alone (they were part of the pool of test H)
Kalshi: will SOFR for day D be at least K? Opens 15:15 UTC on D, closes 12:59 UTC the next working day; the New York Fed prints at 13:00 UTC. Known at the open: SOFR up to D-1.
Chance = share of past changes (last 250 working days, weight doubled for days with the same place in the month: last working day, first, second, 15th and the day after, all other) for which SOFR(D-1) + change >= K, with 1 added to each side; the changes are taken after removing 0.3 of the previous day's change (mean reversion, fitted on 2022 to October 2026 only for its size).
**Main number:** all events since 4 November, any hour of the hourly quotes, first hour whose chance beats price + fee by 5c, one bet a strike. **Pass = above zero with day t above 2, and above zero an hour later and 3c worse.**
