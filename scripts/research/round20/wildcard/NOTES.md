# wildcard lab notes (round 20, fast lane)
- 2026-12-23 15:25: folder was empty (morning agent left no scripts, data or trials). Trials start at 0.
- Not found anywhere in the notes or ledgers (recall + grep): football fan tokens, Pendle fixed yield, IDX warrants/rights under parity,
  coin-treasury company mNAV, S&P deletions, themed-ETF launch fade.
## Ten ideas (order of work)
1 fan tokens around club matches. 2 Pendle PT fixed yield (sell the points hype). 3 IDX rights/warrants under parity. 4 S&P 500/400/600 deletions.
5 themed ETF launch fade (dead ETFs from FTD file). 6 leaking leveraged single-stock ETFs. 7 IDX full-call-auction board exit. 8 coin-treasury mNAV.
9 BNB launch harvest, hedged. 10 stablecoin/TRY pairs premium.
## Log
- 15:35 IDX rights/warrants (idea 3): DEAD for lack of data. The exchange's daily summary has no -W/-R rows, Yahoo has none either.
- 15:35 Data running: `fan_dl.sh` (ESPN match calendar of 10 clubs + hourly token bars), `pendle_dl.sh` (869 Pendle markets, dead ones included, + PT USD bars).
- Queue is long (10+ min a turn): put many questions in one job.
- 16:15 FAN TOKENS WORK (`fan1.py`, data/fan1.log, 1,062 versions): in the 3 hours from kick-off the club's token falls 0.76% against BTC (2,956 official
  matches, t -10), 2.26% on Champions League nights (349), whatever the result; another 0.5-1% in the next day. Short UCL kick-off to +24h: every year 2021-26 positive.
  Catch: spreads of 30-100 bps now (tick size), Binance margin borrow is capped (5,000 PSG = about $1,200), 0.15-0.4% a day. Margin shorts exist since: PSG CITY 2024-01-19,
  ACM 2024-02-22, ASR ATM JUV 2024-04-10, SANTOS perp 2024-10-28, ASR perp 2025-05-06 (titles in data/ann.tsv). BAR, LAZIO, PORTO: not shortable now.
- `fan_dl2.sh`: never-used names on Gate (AFC INTER SPURS ARG POR NAP TRA AVL FB) and the F1 calendar for ALPINE, for a fresh check. `fan2.py` = real costs, walk-forward, fresh check.
- Pendle: v4 price bars come as a CSV string; yields of 9e14 are placeholders (set to nan in pen_lib).
- 16:12 S&P 500/400/600 changes (`sp_parse.py`, `sp1.py`, 1,451 rows, 98% mapped, dead names in): DEAD. Discretionary deletions against IWM: +1.4% week (t 1.6), +1.2% quarter (t 0.6),
  -1.6% year (t -0.5) from the S&P 400; S&P 500 -1.7% a year (t -0.4); S&P 600 leavers +20% a year on average but median -11% (t 1.5). The move is in the 21 sessions BEFORE the change. ~70 cells.
- 16:30 `fan2.py`: same fall on 9 names never used before (Gate: AFC INTER SPURS ARG POR NAP TRA AVL FB, 1,222 matches: -0.73% in 3 h, -1.32% in 24 h, t -5.6; UCL knock-out nights -3.6%)
  and on ALPINE at 114 F1 race starts (-0.65% in 6 h, t -4.2). CHZ itself does not fall. UCL knock-outs on Binance: -4.7% in 24 h.
- `fan3.py`: 240 book versions with tick spread, fees and borrow, 97% positive since 2021. Rolling, only what could be shorted, Feb 2024 to Dec 2026: 15.8% a year at 1/4 equity a trade
  (ten best past rules averaged), Sharpe 2.07, worst fall 5.2%. Random days lose 25%. Weak spot: 2x costs kills the plain UCL 24 h rule. NEXT: real fills from trade prints (`fan_ticks.sh`), add ALPINE/ASR/SANTOS perps.
- `etf1.py`/`etf2.py`: themed ETF launch fade, running.
- 16:40 Pendle fixed yield, dollars (`p1.py`, `p2.py usd`, 288 versions): buying the 3 to 10 highest fixed yields and holding to maturity: rolling 2.5% a year 2024-26 (16.9, -1.4, -6.6), worst fall 28%.
  Tokens that broke: YU -72%, msY -65%, sKAITO -55%, apxUSD -8%, USD0++ -4%. All 299 held to maturity equally: 22.5% a year in 2024, 9.5% in 2025, 5.8% in 2026 before costs. DEAD as a picker.
- 16:55 Pendle, ETH side hedged with the perp (`p2.py eth`, 288 versions): 22.6% in 2024, 7.1% in 2025, 0.8% in 2026. The points boom is over: DEAD now.
- 16:58 `etf2.py`: new ETFs (dead ones in, 2,944 unlevered) trail SPY by 8.3% in the year after month 2, t -12, every launch year since 2010; the ones that ran up since launch by 11% to 22%.
  Suspect: most of it may be "any fund that is not SPY". `etf3.py` compares with older funds and builds the short book.
- `idx_dl.sh`: IDX daily summary with coded remarks (position 5 = board, 4 = monitoring board; letters from position 19), July 2021 on. `idx1.py` = event study.
- 17:25 Pendle spread over 20 to 40 names (`p3.py`, 24 versions, idle cash in bills): rolling 4.0% a year = Treasury bills. Pendle is DEAD in every form (600 versions).
- 17:30 `fan4.py` on real prints (776 of 1,103 matches downloaded so far): a 6-hour kick-off short earns +0.34% a trade net on average, UCL knock-outs +2.72% (50 trades). Rolling top 10 rules:
  11.8% a year 2024-26, Sharpe 1.62, worst fall 3.5%, falling by year (24.5, 7.2, 3.7). Only about $1,500 is sold into the bid in the last 10 minutes: this is a small-account trade.
- 17:50 `etf3.py` (24 cells): against SEASONED funds new ETFs lag only 2.2% a year (t -2.2), 1.3% after SPY beta (t -1.3): less than the borrow fee. The big number in etf2 was "anything against SPY". DEAD.
  Hint only: funds aged 2-8 months that ran up lost 8.7% a year to seasoned ones (t -2.5, about 6 funds a month, best of 24).
## Third run (from 21:18)
- IDX monitoring board and letters (`idx1.py`, about 200 event-horizon cells; `idx2.py`, 120 versions with costs): DEAD. Leaving the board: nothing. Entering it: -3.6% next day, then a rebound that lives on 5 trades (best excess t 1.0, median trade -5%).
  Letter E (negative equity) added: -6% to the market in 10 days (t -3.7): useful only as a "do not hold" flag.
- Boros (`b1.py`, 5 rules): fixed rate against realised funding = 0 on average, six months of data. DEAD.
- `notice_dl.sh` = every Binance notice title since 2017 with its release second (11,362); `body_dl.sh` = texts of 916 rule-change notices (collateral ratio, leverage tiers, tick size, borrowable coins). Idea: forced flows from exchange rule changes, "notice miner".
- **KICK-OFF SHORT, final (`fan6.py`, data/fan6.log): ridge model of the expected fall, refit each January, real prints: 35.5% a year 2024-26 with no dollar limit (43.4, 35.4, 25.3), Sharpe 2.9, worst fall 1.8%;
  $5,000 account with today's borrow caps and 2% of volume: 34.4%; $25,000: 25.2%; $100,000: 12.0% (3.1% in 2026).** 242 matches on 174 days, +2.1% a trade, 65% win. 1% extra slippage: 19%. Without PSG 21%, without UCL knock-outs 19%.
  Never-used clubs on Gate: matches with expected fall over 1.5% fell 2.4% in 6 h (43). `returns_kickoff_short.csv` = the $5,000 account. Unknown: whether Binance has the coins to lend on match night.
- OKX loan rate as a signal (`loan1.py`, 14 cells): coins that cost over 100% a year to borrow fall 5% in a week, but shorts pay 3.9% funding for it. DEAD.
- BNB against BTC+ETH after free-token notices (`bnb1.py`, 63 cells): +1.0% in 72 h (t 2.2, 181 notices, drift 0.2%). Weak; at most a hint.
- Notice titles (`notice1.py`, 24 kinds x 7 horizons, 168 cells): only fresh Binance listings in 2025 stand out (known listing fade). Bodies (collateral ratio, tick, leverage tiers) still downloading.
- Binance collateral-ratio changes (`body_dl.sh`, 195 notices read, 661 coin events): no fall after a haircut cut, no rise after an increase. DEAD. Tick size and leverage tiers: nothing (bodies stopped half way on purpose).
- US Congress trades (`cong_dl.py`, `cong1.py`, `cong2.py`; ZipLime/congress-trading, 134k reports by filing day, 48 copy books): rolling 15.0% a year against SPY 14.4%, alpha 2.0% (t 0.9). Buys do as well as sales. DEAD.
- Treasury auctions (`auct1.py`, `auct2.py` 240 versions): TLT falls 22 bp in the 4 days before 10 and 30 year auctions (t -3.3) and gains 41 bp in the 10 days after (t 4.2); rolling result: see log auct2.
- Listed football clubs (`foot_dl.sh`, `foot1.py`, `foot2.py`; 13,669 matches of 15 clubs since 2003): shares lose 0.49% to the index from the last close before kick-off to the next close (t -11), 1.0% in Turkey, 3.0% on spring European nights after a run-up.
  But the four that can be shorted (BVB, Juventus, Lazio, Man United) gave +0.85% a trade net (148 trades, t 2.0) and lost money after 2020. DEAD as a trade, strong support for the fan-token rule.
- USDT/IDR on Indodax, hourly since 2018 (`idr_dl.sh`, `idr1.py`, 104 cells): its night move foretells the Jakarta open gap (rank corr -0.21, 2,167 days) and nothing after the open. Not tradable, good for the morning brief.
- Network upgrades (`up_dl.sh`, `up2.py`): 169 events 2020-23: coin falls 2.3% to the average coin in 4 days from the upgrade hour (t -3.2), control days +0.5%. 2024-26 texts still downloading: that is the fresh test.
- **UPGRADE FADE works (`up_dl.sh`, `up2.py`, `upfade.py`, data/upfade.log): 384 upgrades of 76 coins on 336 days, 2020 to Dec 2026.** Short the coin's perp from the announced upgrade hour, long BTC+ETH. Excess fall to the average coin 1.8% in 96 h (t -4.2), every year negative; control days +0.4%.
  Net +1.6% a trade (96 h, hedged, t 2.9, 67% win). Rolling top 5 of 50 settings, 1/4 equity a trade: 12.1% a year 2022-26 (20.2, 19.9, 13.2, 6.0, 1.9), Sharpe 0.90, worst fall 14.7%; 2x costs 7.3%; luck (other hours, 60 draws) mean -2, 95th 54 against 76 total. `returns_upgrade_fade.csv`.
- Auction clock: rolling 5.7% a year over cash 2010-26, Sharpe 0.63, but -2.9% a year since 2022 (`auct3.py`: the rebound after auctions is gone since 2018 in yields, TLT and ZB alike; it was there 1990-2018). DEAD now.
- Running: `promo_dl.sh` = texts of 419 coin promotions, for `promo1.py` (does a coin fall when its trading prize ends?).
- **PRIZE END FADE, first look (`promo_dl.sh`, `promo1.py`, 130 of 419 texts, all 2026): when a coin's trading tournament ends it falls 5.3% to the average coin in 96 h (110 events, 89 days, t -3.7, median -4.4%). From the notice or the start: nothing.** Older texts are downloading: they are the test. Next: `endfade.py` with the engine of upfade.py.
- Bybit check (`bybit_dl.sh` = all 8,818 announcements with start and end times; `bybit1.py`): after a coin prize ENDS on Bybit the coin falls 2.8% to the average coin in 96 h, 4.2% in 168 h (317 events, 248 days, t -3.5/-3.9); from the START 6.0% in 96 h (241, t -4.7). Same-age coins without a prize: 0.
  It sits in coins younger than 180 days. Next: `campfade.py` = both venues, starts and ends, rolling choice. Binance texts still coming (`promo_dl.sh`, 618 wanted).
- **Upgrade fade confirmed on a second source:** Bybit's own notices (`bybit_up_dl.sh`, pages; `up3.py`): coins Binance never announced fall 2.3% to the average coin in 96 h too (32 events in 2026 so far, t -2.3). The pages for 2025 and 2024 are still coming. `fades.py` = final engine
  (alts basket hedge from `altidx.py`, volatility sizing): 150 versions, rolling 15.0% a year 2022-26, Sharpe 1.10, worst fall 17%, 2x costs 6.7%, luck 0 of 40 draws above. Then: run up3.py, point fades.py to up_all.parquet, final numbers.
- Prize fade (`campfade.py`, `fades.py`, 162 versions): 584 young-coin events, +2.8% a trade net (t 3.4), but the rolling book lives on 2025 (-10, +11, +129, 0): MOONSHOT at best.
- Notice miner (`miner.py`, 23 kinds x 3 holds x 2 hedges x long or short = 276 versions, yearly choice): rolling -10.6% a year. DEAD. So the yearly choice does not make money by itself; the upgrade and prize fades work because of their event hour.
- 23:00 **FINISHED.** Full second-source check weakened the upgrade fade: all 581 Bybit pages give 228 coins-events Binance never announced, 2024-26: -0.65% in 96 h (t -1.2), net 0 at 96 h, +1.74% at 168 h (t 2.2). Joint list of 610 events: rolling 18.0% a year 2022-26 (15.6, 32.7, 29.3, -1.2, 16.0), Sharpe 0.94, fall 22%, 2x costs 3.8%.
  Prize fade with all 618 Binance texts: 36.1% a year, -4.6% without 2025, 2026 -14.6%. Results in `report.md`, versions in `trials.csv` (5,374). Order to rebuild: `*_dl.sh`, `upfade.py`, `bybit1.py`, `altidx.py`, `run_final.sh`, `picks_2027.py`.
