# Price gap lab: routes and kill rules (written 2026-12-22 before any number was read)

Design = before 2024-01-01. Choose on odd calendar quarters, check on even ones. Sealed = 2024-01-01 on, one read after FREEZE.md.
Cost of a spot-perp round trip (four fills): alts 2 x (0.10 + 0.05 + 2 x 0.10) = 0.70%, BTC/ETH 0.38%, memecoins as alts here
because the pair is traded in liquid books only, with the 100 bps memecoin class shown as a stress. (Lead's carry.py uses lib.SLIP
by class; both are reported.) "Edge" = mean gain at the NEXT bar's open, not at the signal close.

| Route | Who loses the money | Kill rule |
|---|---|---|
| R1 Gap convergence: perp above spot by X, long spot + short perp, out at Y or after T hours | Leveraged buyer who pays a premium for the perp because he has no cash for spot | Every (X, Y, T) cell with 40+ trades in odd quarters has gross below 2x cost, or the best cell is not above zero net in even quarters |
| R2 Stamp capture: the same pair opened 1 to 3 hours before a stamp whose estimated rate is above F, out after 1 to 3 stamps | The same buyer, who pays the stamp because he will not close for it | Funding + gap change below 2x cost in odd quarters, or net at or below zero in even quarters |
| R3 Pairs that must move together (wrapped or staked token against its base; two contracts of one project; cointegrated majors) | Forced seller of the wrapper, or a crowd in one leg | Mean reversion after the next open below 2x the four-leg cost, or under 20 events in design |
| R4 Basket: every R1/R2 pair at once in one marked-to-market book | as R1 | Green days not above the best single rule, or return a year on full capital below 3% |
| R5 Two exchanges: Binance perp against Bybit perp of the same coin, short the dear one, long the cheap one (no borrow either way) | One venue's crowd, and capital that is slow to move | Gross at the next open below 2x cost (0.05 + 0.055 + slippage, each way) in odd quarters, or net at or below zero in even quarters |
| R6 Settlement: a perp named for delisting must settle at the index; the gap has a fixed end date | Holders who are late | Under 20 events in design, or gross below 2x cost |
| R7 Perp BELOW spot (needs a borrowed coin) | Short crowd | Map only. No history of borrow rates or borrow limits here, so it cannot be judged and is not traded |

Order: map, R1, R2, R4 on the survivors, then R5, R3, R6.

Added after the pair check (extremes of the gap only, no returns read): the gap is rarely far above zero (99.9th percentile near 0.5%), but
falls to -10% to -50% in crashes, when the perp drops below spot.

| Route | Who loses the money | Kill rule |
|---|---|---|
| R8 Inventory: hold long spot + short perp in liquid coins all the time, close the pair when the perp falls X below spot, open it again when the gap is back above Y. Sells the crash gap without borrowing a coin | Liquidated longs who sell the perp at any price | Mean gain a cycle at the next open below 2x cost in odd quarters, or the whole book (with the idle time in it) earns less a year than cost-free holding of the same pairs, or even quarters at or below zero |

After the edge map (edge_map.csv): perp ABOVE spot by 1%+ gains 0.69% from the next open against 0.70% cost, 2%+ is 35 events in four years.
Perp BELOW spot by 1%+ happens 1,431 times, 2.7% is still open at the next open and most of it closes in 4 hours. The rich side is the side
that needs a borrowed coin, so two routes that get it without a borrow:

| Route | Who loses the money | Kill rule |
|---|---|---|
| R8 (above) | | |
| R9 Forced-sale gap: buy the perp that trades X below its own spot, short the same amount of BTC/ETH (or an equal-weight basket of the other perps) against the market move, out when the gap closes or after T hours. The gap is the measure of forced selling; the hedge is only against the market, not the coin | Liquidated longs | Mean hedged gain from the next open below 2x cost (0.44% round trip) in odd quarters, or net at or below zero in even quarters, or the perp leg does not carry at least half of the gap's closing (the spot falls to the perp) |

R1 result (r1.csv, r1b.py): best premium-confirmed cell nets +1.0% odd / +0.6% even, win 87% / 73%, but by year 2020 +0.6%, 2021 +1.2% to +2.2% (win 89-96%),
2022 +0.0%, 2023 -0.1% (46 trades in the two years together). Two thirds of the gain is funding. Alive only while leveraged longs pay; kept as "R1 bull" for R4.

Results so far (design). R8 (r8.csv): the crash-gap exit adds 2 to 6 points a year to a standing book of pairs, and turns 2022 from -2.4% to +2.7%; alive. Entering for 3 days
because a crash gap looks likely (prop_map.py): at most 0.30% gross against 0.70% cost; dead. R9 (r9_map.py): the perp carries about half of the closing and the hedged win rate is 46-57%;
dead for this goal (a coin flip with fat winners, not an arbitrage). R2 (r2.csv): 1 to 3 stamps never cover four fills (net -0.5% to 0.0%); 9 stamps (3 days) at an expected rate above 0.2% net +0.5% to +1.8%,
but 2,060 of 2,279 such events are in 2021; the short version is dead, the 3-day one joins R1.
R1 at one minute (m1_map.py, random sample): gaps above 1.5% are about ten times as frequent as on hourly closes and gain 0.9-1.25%; worth the full download.

| Route added | Who loses the money | Kill rule |
|---|---|---|
| R3a BETH (staked ETH) below ETH: long BETH spot, short ETH perp | Staker who cannot wait for redemption | Under 20 events, or gross below 2x cost |
| R10 Stablecoin below its dollar: buy at X below 1 USDT, sell near par. Every Binance dollar token in the archive, UST included | Panic seller | Under 20 events, or mean net at or below zero with UST in |
| R1m R1 and the crash exit decided on one-minute closes and filled at the next minute's open | as R1 | Net at or below zero in even quarters, or alive only in 2021 |

R3a: BETH/USDT exists from 2023-03 only, 7 events; dead (under 20). R10: 171 trades a coin-hour below 0.995 net +0.42%, win 88%, but two UST trades lose 32% each (mean +0.05% with them) and only 10 trades
fall in 2022-23; dead. R5 on hourly bars (r5.csv): 43 events above 1% in three years, the gain sits in 12 trades of 2021. R5 at ONE MINUTE on 300 random coin-days (r5m.py): above 1% 39 events, +0.74% net after an hour, 79% win;
above 1.5% 21 events, +2.4%, 81% win, most of them in 2022-23. Alive: full download next.
Selection of the coin-days to download must not look at how the gap ends: a day is taken when the hourly premium index of EITHER exchange goes past 1% in either direction, both legs liquid ($5M a day, 30-day median).

R1m (r1m.csv): perp 1.5% above spot on a closed minute, out at the first hourly close with the gap at zero or after 24 h: 344 trades, odd +1.38% net, 93% win; even +2.74%, 81%; every year positive
(2020 +1.36%, 2021 +2.24%, 2022 +1.64%, 2023 +0.76%). With the harder fill (mean of the next minute) +1.07% / +1.67%. Alive. 1.0% is alive in 2020-22, flat in 2023; 0.75% is dead on the harder fill.

Speed check (desk.py). Bybit writes the previous close as the open of each candle, so a fill at "next minute's open" is a fill with no delay. Judged instead on a fill a full minute late (next minute's CLOSE), both ways:
R1m 1.5% / 24 h: odd +0.36% 65% win, even +0.51% 42% win (2023 -0.05%). R5 1.5% / 24 h on the first half of the data: 2021 +1.72%, 2022 -0.22%. Most of the gap is gone within the minute.
So the edge depends on seconds, which minute bars cannot judge. Next step: trade-by-trade files for a random sample of events, fills 1, 2, 5, 10, 30, 60 seconds after the signal.
Kill rule for the minute routes: net at or below zero in 2022-23 at a 5 second delay, buying at the worst price of that second and selling at the worst.

Tick files (ticks.py; 67 spot-perp and 33+ Binance-Bybit events, random): at a 5 second delay and the worst price of the second, 2022-23 nets -1.09% (27% win) on spot-perp and -1.02% (30% win) on Binance-Bybit;
at the last price of the second +0.71% / 45% and +0.27% / 48%. The 80-95% win rates of the minute bars are the fill, not the edge. R1m and R5: dead by the kill rule. Only a co-located desk can have them.
R8: finalist A (inventory.py). Margin cap 1.35 chosen because the shorts' open loss then stays under 12% of the account against a 25% margin wallet (r8cap.py); caps 1.5 and 2.0 pay more but need money moved between wallets.

Route added: R2b hot-funding pair, days not hours: open at any hourly close when the premium says the next rate is rich, leave when it is not, after 3 to 5 days at the latest, or at a crash gap.
Kill rule: net at or below zero in even quarters, or win rate not 15 points above break-even in both halves.
R2b (r2b.py, 12 versions): expected rate above 0.30% a stamp, out under 0 or after 5 days: odd +1.77%, 92% win (needs 17%); even +1.78%, 79% (needs 20%). Passes its rule, but 2022-23 gave 6 trades, 5 losers. Finalist B.

Sealed read (2024-01 to 2026-11, once): A passes every line of its freeze, B fails (17 trades, needs 20; green days 59%, needs 60%). R4 (basket) is what A is: 30 pairs at once in one marked-to-market book.
R6 was not run: a perp settles at the index within its last hour, the lab judged there were too few dated notices with both legs before 2024 for 20 events, but did not count them. R7 map only (edge_map.csv).
