---
type: research
status: done
tags: [research, crypto, idx, us, options, macro, round-19]
source: claude
updated: 2026-12-23
---
# Strategies round 19 (2026-12-22)

Rassam: "improve current strategies, make new strategies, improve already good ones, and improve the bad ones", with the old rules set
aside, and later "wire the survivors to paper when the swarm finishes". Decision: D-220. Files: `scripts/research/round19/`
(`STATE.md` the log, `survivors.json` full rules and reviews, `labs.json` everything tried, `portfolio/review.md` the mix).

## Answer
- 16 labs made 28 claims in about 95,560 versions. A second agent rebuilt each claim: 27 survived, 1 broke (Polymarket Buy-NO).
- **25 of the 27 trade on paper** since the night of 22 December 2026, each on its own account. Two stay out: they need a live futures curve,
  which has no free source.
- A backtest is not a profit. The realistic figure after review for a mix of them is 12% (Steady), 17% (Aggressive) or 22% (Moonshot) a year.
- Why the older paper accounts lost: on IDX, all 25 closed trades were near misses their own strategy had refused. In crypto, costs:
  +355 USDT before them, -4,726 after.

## The survivors, with the reviewer's rebuilt numbers
| Strategy | Verdict | % a year | Sharpe | Worst fall % | Paper module |
|---|---|---|---|---|---|
| Flow Book v2 (average of the whole grid, plus trend) | HOLDS | 34.3 | 2.11 | 10.3 | `flow_v2.py` |
| Flow machine (facts chosen from the past only) | HOLDS | 33 | 2.01 | 11.4 | `flow_machine.py` |
| IDX 52-week Leaders Book | HOLDS | 35.1 | 1.79 | 30.8 | `idx_leaders.py` |
| IDX Leaders Five with pyramid | WEAKER | 35.8 | 1.3 | 40.7 | `idx_leaders.py` |
| Listing Short 2 (perp age, hedged) | HOLDS | 33.1 | 1.34 | 35.4 | `listing_short.py` |
| Unlock Jump Short | WEAKER | 8.2 | 0.66 | 14.9 | `unlock_short.py` |
| Strongest-coin rotation | WEAKER | 60 | 1.34 | 45.1 | `coin_rotation.py` |
| Rotation plus BTC/ETH trend in one account | WEAKER | 77.1 | 1.46 | 48.5 | `coin_rotation.py` |
| Failed-bounce short against BTC (rescued bear rally fade) | WEAKER | 14.4 | 0.89 | 28.4 | `bounce_short.py` |
| IDX Trend State Book | HOLDS | 19.4 | 1.21 | 23 | `idx_trend_state.py` |
| IDX Rescue Book (weak rules pooled) | HOLDS | 22.3 | 1.27 | 31 | `idx_trend_state.py` |
| ML book (learned long/short, yearly best 20 of 192) | WEAKER | 21.5 | 1.93 | 13.6 | `ml_crypto.py` |
| Winner picker (long likely big gainers, short the top 100) | HOLDS | 26.4 | 1.71 | 14.9 | `ml_crypto.py` |
| Neural Rank Book | HOLDS | 33 | 1.5 | 24.3 | `idx_neural.py` |
| Neural Three | HOLDS | 48.6 | 1.57 | 39.1 | `idx_neural.py` |
| Leveraged Engine A (rotation + tech dip overlay) | HOLDS | 26.6 | 0.82 | 41.7 | `us_engine.py` |
| Leveraged Engine B (Engine A + bitcoin trend sleeve) | HOLDS | 40.2 | 1.12 | 42.2 | `us_engine.py` |
| Lock-up Fade | HOLDS | 11.6 | 0.95 | 24.2 | `lockup_fade.py` |
| Insider Scorecard | WEAKER | 7.7 | 0.51 | 42.4 | `insider_score.py` |
| New-venue listing fade | WEAKER | 8.9 | 0.65 | 22.5 | `venue_fade.py` |
| IDX event book (accounts plan, split plan, dividend anniversary) | HOLDS | 32.5 | 1.88 | 24.3 | `idx_events.py` |
| Cascade rebound | HOLDS | 14 | 0.71 | 32.3 | `cascade_rebound.py` |
| Volatility regime options book (BTC and ETH, Deribit) | WEAKER | 17 | 0.94 | 20.3 | `vol_regime.py` |
| Trend-carry futures book | HOLDS | 1.6 | 0.86 | 8.7 | not on paper |
| Macro mix | HOLDS | 1.4 | 1.07 | 3 | not on paper |
| HLP house vault (idle dollars) | HOLDS | 13.6 | 1.16 | 0.9 | `hlp_vault.py` |
| Discount Snapback (US closed-end funds) | HOLDS | 26.7 | 1.11 | 51.4 | `us_discount.py` |

## Read the paper results with this in mind
- **Flow Book v2 and Flow machine are one bet**: their targets correlate 0.91. The machine runs at about twice the size. The version of the
  machine that trades (trend layer, no volatility target) had 30.7% a year, Sharpe 1.80 and a 16.4% worst fall, not the figures in the table.
- **Rotation**: the high figure is from before 2022. Since then about 5% a year alone and 8% with the BTC/ETH trend, against 20% for simple BTC trend.
- **ML book**: plan on 6 to 12% a year. **Winner picker** lost 8.6% in the reviewer's test on 1 to 21 December.
- **IDX event book**: loses 5.8% a year without 2025. Its split purchases read the filings on idx.id
  (Rassam allowed it on 2026-12-23). Without splits the lab's book has Sharpe 2.01 against 2.06 from 2024 on.
- **Lock-up Fade**: no gain since 2022; the borrow fee is an assumption. **Insider Scorecard**: not a proven edge (t = 1.0); the lab lost 24.6% from
  June to November 2026.
- **Unlock Jump**: DefiLlama rewrites old supply figures, so its backtest may be flattered. Dated copies are saved from now on.
- **Asleep Mac**: Cascade rebound buys only within the hour, Listing Short only from 08:00 to 14:00 local time, the IDX event book tops up between
  08:45 and 08:59 WIB, the insider book reads filings from about 10:30 WIB.

## Dates to keep
- **1 January 2027:** confirm IDX's new price limits (provisional in `config/markets.yaml`). Redo the 2027 picks on the full year: Flow machine
  (`wire_flow_machine.py pick 2027`, a near tie), rotation (`wiring_rotation/`). Commands are in `STATE.md`.
- **31 March 2027:** refit the ML models (`wiring_ml/train.py 2027Q2`), or both ML books stop with an error. The same each quarter.
- **January 2028:** new yearly picks and IDX neural nets, or those books stop with an error.

## Left open
- Trend-carry futures and Macro mix: Yahoo no longer serves most expired contracts, so curve prices would have to be saved daily first.
- The 5% open-risk cap and the margin check are not enforced in the old paper account (`portfolio/risk.py`, `NOT_CHECKED`).
- NASDAQ Gap Drift and Harmonic grades rest on today's Nasdaq-100 list; Gap Drift's mean R from 2017 is 0.39 on the list as it was, not 0.68.
- The older Listing Decay Short counts age from the first Binance spot bar and misses perp-only coins; Listing Short 2 does not.

## Tried and dropped (162)
Kept so that nobody repeats them without something new.

### flowbook
- Rolling ridge regression on all 68 facts: Sharpe 0.10 to 1.03 in 2022-26, against 1.31 for the live book
- Price facts alone (momentum, highs, volatility, skew) in a rolling ridge: Sharpe -0.42 to -0.78
- Funding alone, 3-day: Sharpe 3.00 in 2020-21, 0.12 in 2022-26
- Removing the market and 1 to 3 shared price moves from the weights: at best equal to plain fifths (1.62 against 1.64); removing 3 cuts Sharpe to 0.66 to 1.07 on the sets I read
- Average trade size and trade count from new Binance files: net Sharpe -0.53 to 0.35
- Spot buying alone: Sharpe 0.47; open interest change alone: -0.30
- Tilting the legs with the alt trend: return up to 61% a year since 2021, but Sharpe falls from 1.89 to 1.39-1.81 and drawdown rises to as much as 39%
- Bitcoin hedge: helps v2 alone (1.90 to 2.07) but not once trend is added (2.31 to 2.29), and drawdown rises from 13.6% to 18.3%
- Loss brakes: halving after an 8% drawdown gives 2.29 against 2.31; halving after a losing month gives 1.97
- Wider universe: top 250 coins 0.90, top 150 1.31, against 1.66 for the top 80
- Timing the whole market with total flow, funding, crowd or open interest: Sharpe 0.06 to 0.73, little added beside the book
- Splitting the book over 00, 08 and 16 UTC: the Sharpe of 3.03 is false, caused by averaging daily returns with shifted hours; on weekly returns it is 2.52, the same as one hour

### idx52w
- Patching v10, Alt v4 and Calm v5 (re-entries, strength filter, bigger risk, slower exits, pyramids): 480 versions chosen yearly made 19.6% a year, Sharpe 1.03, worst fall 41.9%, against v10 as it is at 14.8%, 1.05 and 27.2%. More return, no better quality.
- Slower exits: median Sharpe 0.86 with a 200-day-average exit against 1.09 with the 3 ATR trailing line (grid 1).
- Selling everything when breadth falls under 40%: median 13% a year against 26% when the gate only stops new buys (grid 3).
- Ranking by residual momentum instead of steady momentum: Sharpe 1.82 against 1.91 (one-change test). It was not tested as a position sizer here.
- Parking idle cash in a third each of gold, dollars and rupiah bills: 40.3% a year against 40.2% with plain cash, at 0.3% a move.
- Parking in gold alone: grid 4 rises from about 40% to 46% a year, but mostly since 2020, Sharpe falls from 1.96 to 1.84 and 2026 turns from +13% to -17%.
- Cutting the book to 25% volatility: Sharpe 1.94 against 1.96.
- Half Leaders, half F2 (round 18): not dead but not proven. From 2021-04 the worst fall drops from 24.7% to 17.7% and days correlate 0.25, with one fixed leaders rule already seen on those years.

### shorts
- Round 18's stop judged on the 4-hour close: no better on the wider event set. Median Sharpe 1.03 against 1.12 for a touch stop, median drawdown 38% against 30% (360-version grid).
- Young-coin short baskets rebalanced daily: 243 versions, best Sharpe 0.68 with 57% drawdown.
- Several overlapping entries a coin on the listing short: Sharpe falls from about 1.7 to 1.3 and drawdown rises to about 60%.
- Hype fades on coins 60 to 400 days old (after 2x, 3x, 5x runs, +50% or +100% weeks, volume spikes): 18 versions, mean -0.20R to +0.015R a trade.
- Ordinary token unlocks below 15% of unlocked supply: no consistent hedged edge in any of 9 windows around the date. Low float by itself: under 10% float t 1.4 and the wrong sign for a short.
- Delisting notices with a longer hold: 125 trades, rolling 2024-26 +24.8% a year if entered at the first hourly open, +7.4% one hour later, -9.2% six hours later; -0.02R a trade without the best 5 days.
- Listing short on coins first listed on MEXC, Gate or KuCoin that later came to Binance or Bybit: 378 trades, -0.07R (sample holds only later successes and survivors).

### trend
- Donchian, squeeze and volume breakouts with wide trailing stops, spot longs, 8,192 versions: rolling +16% to +27% a year (20+ versions chosen by Sharpe or return/drawdown), all earned in 2020, 2021 and 2023. Only 10% of versions made money in 2025.
- Pyramiding winners: average trade rose from +0.45R to +1.01R, but median Sharpe went from 0.55 to 0.53.
- The same breakouts on perps (8,192 versions, dead coins and funding included): -23% to +1% a year from 2022 when 20 or more versions are chosen.
- Life-high breakouts on young perps: rolling +23% a year from 2022, but -6% without one coin (MYX). The same picks lost 14% a year on spot and 4% on Coinbase coins never on Binance spot.
- Shorting breakdowns (6,144 versions): -1% to +4% a year from 2022. Gains in 2022 are given back in 2023 and 2024.
- Shorting the weakest coins in a falling market (2,720 versions): about 0% a year from 2022 (-1.3% to +1.1% with 20 or more versions chosen).
- Trend on the alt/BTC ratio: all 16 versions lost money. Holding short alts all the time lost 45% to 53% a year.
- Deciding the rotation every 4 hours: Sharpe 1.09 against 1.42 for the same grid once a day (perps, from 2021); -4% a year since 2022.

### rescue_crypto
- Exact mirror of 15 crypto files (Donchian v1/v3, squeeze, crash rebound, ICT, EMA pullback and others): best is Donchian v3 in coins ranked 101-250 against BTC, 83% of trades won but Sharpe 0.38 and 62% drawdown
- Reversing the steadiest hourly losers (short after a 4h pump, short a 24h low, top 40, 24h hold): about 0.5% a trade before costs; the pump mirror's Sharpe falls from 0.73 to 0.13 after costs, the 24h-low mirror's from 0.70 to -0.14
- Blind rolling choice among 3,264 rule accounts or their families: best Sharpe 0.43 over 2022-26, most versions negative
- All bad rules as inputs to one ridge model: best Sharpe 0.78 in the top 40, negative in coins ranked 41-150; taker flow with funding alone gets 1.52
- Dip buy in an uptrend against BTC (twin of the survivor): Sharpe 0.20, 52% drawdown
- Flow filter on the survivor: Sharpe 1.16 to 1.24 against 1.40 without it
- Alt-season filter on the survivor: Sharpe 1.07 to 1.21 against 1.39 on perps
- Maker entry on the survivor: 97% filled, only +0.8 points a year
- Joining the survivor to the Flow Book half and half: rolling Sharpe 1.50 against 1.65 for the Flow Book alone (2021 to November 2026)
- Crash rebound on top of the survivor: 2021 to November 2026 Sharpe 0.78 to 0.83, drawdown 22% to 31%
- Flow Book with each leg gated by trend: Sharpe 1.36 to 1.85 against 1.81 ungated, no clear gain

### rescue_stocks
- NASDAQ Gap Drift: +2.56% a trade over SPY on today's Nasdaq-100 list (2017-26), +0.82% on the list as it was (day t 1.7), -0.04% on the S&P 500, -1.10% on mid and small caps.
- Gap Drift with real earnings dates (58,661 SEC 8-K item 2.02 reports): hedged drift changes sign between eras for large caps, and mid and small caps drift slightly down.
- Gap Drift turned into a hedged short on mid and small caps: best version 1.7% a year after costs, Sharpe 0.35 to 0.39.
- NASDAQ Oversold Reversal: over 70% wins, but only +0.09% a trade over SPY on the S&P 500 (2017-26) and +1.01% on the real Nasdaq-100 with day t 0.8. It is a market bounce.
- Oversold share as an SPY or QQQ trade: 4 to 5% a year at best, Sharpe 0.3 to 0.4, invested 2 to 11% of days.
- NASDAQ Harmonic PRZ: -0.25% hedged over 20 days on the S&P 500 (4,722 signals), -0.48% on the S&P 400.
- Boosted trees on 29 US facts, refit yearly from 2012: rank correlation about 0.01, alpha about -4% a year against SPY and QQQ.
- Buying the most fallen large caps on wide-selling days: mostly beta, and it changes sign between eras.
- IDX single rule families alone: 4 to 20% a year for the weak ones in one fixed setting, against 31.8% for the pool in that same in-sample setting.
- IDX 10-session exits: mean trade -0.1% over all rules; the same signals make +4.8% with the slow exit.
- Idle rupiah in QQQ: 31.1% a year, but Sharpe falls from 1.41 to 1.32. Extra market risk, not an edge.

### ml_crypto
- Trees, forests and ridge forecasts on the top 100 coins: Sharpe 0.0 to 1.1 after costs; the more shrunk the model, the better it did
- Learned mix in the top 100: Sharpe 1.34, but it adds nothing to the Flow Book machine (alpha t -0.1)
- Small neural net on mid-size coins: Sharpe 0.77 to 1.33, below the simple shrunk mix
- 8-hour decisions: hourly facts earn no more at 8 hours than at 7 days before costs, and 0.67 Sharpe at best after costs
- Risk-model (correlation-aware) books: Sharpe 1.23 at best against 1.34 for the plain book; turnover costs ate the lower risk
- Trees long/short on coins ranked 101-300: Sharpe -0.30 to 0.07 once the leaking facts were removed
- Linear mix on coins ranked 101-300: Sharpe 0.34 to 0.54, and 0.0 to 0.27 at 0.3% a side
- Long-only winner picking in the top 100: -46% to -17% a year; a Bitcoin trend switch gave -42% to +9%
- Winner picker without a hedge: 13% a year with an 80% drawdown; hedged with BTC and ETH only: 27% a year with a 68% drawdown

### ml_idx
- Adding exchange data to the models (foreign flow, trade count, ticket size, monthly profit table): 9 of 11 models picked a worse top ten in 2021-26, e.g. 5.4% against 6.8% excess over 60 sessions
- Linear (ridge) rank models on 20 and 60 sessions: 9% to 15% a year; they pick quiet stocks, not winners
- Model ranking inside the leaders list of lab idx52w: 45% to 49% a year against 52% for plain strength
- Buying only when the forecast is above a level (a model-made bear switch): no steady gain; at the highest level the weekly books made 12% to 23% a year
- Rp 5 bn account limited to names over Rp 10 bn a day: 12.8% a year with a 48.3% fall (10 names), 3.4% (20 names)
- Selling everything in a bear label: median 29.4% a year against 37.3% with no gate, Sharpe 1.49 against 1.58
- Smoother scores or skipping stocks with a tick over 1%: no gain (31.2% and 31.3% against 30.9% a year in the monthly book)
- Picking the single best past book each January on the first grid: 14.0% to 23.2% a year, worst fall 46% to 72%; replaced by neighbourhood marks

### us_leverage
- Short volatility (SVXY style, VIX term-structure gates): Sharpe between -0.26 and 0.67 in 2019-26 across 12 gates, most below 0.5, with drawdowns of 32% to 72%
- Long volatility in backwardation or on VIX spikes: best of 10 versions made 7.8% a year with a 52% drawdown; most lost money, down to -23% a year
- Turn of month: strong until 2012 in almost every index (t 2 to 5), gone since 2013 (SPY 6 bp a day against 6 on other days)
- Single-index trend on 3x funds: TQQQ above the 200-day average made 18.5% a year since 1973 with an 86% drawdown; since 2013 the days below the average earned more than the days above
- Ridge forecast model on QQQ and SPY: 13.5% to 18.0% a year with 56% to 85% drawdowns, Sharpe 0.49 to 0.57 against 0.65 for plain QQQ. On SMH it reached Sharpe 0.65 to 0.82 with 54% to 75% drawdowns, but adding it did not improve the mix
- Fitted Kelly stack of simple sleeves: 12% to 21% a year, Sharpe 0.68 to 0.80, drawdown up to 73.5%
- Picking one dual-momentum version each January: 15.8% to 17.5% a year, Sharpe 0.58 to 0.64; averaging all versions worked better
- Overnight-only book: not run; a 0.1% round trip every day costs about 25% a year

### us_factory
- Insider cluster rule grid (576 versions, rerun without offering clusters): rolling chain 8% to 12% a year, Sharpe 0.53 to 0.65, about 0% at 2x costs
- Insider Scorecard plus idle money in SPY: 18.1% a year on the measured spread, the same as SPY at that volatility (18.4%)
- Insider Scorecard retrained net of the measured spread, with spread limits: 6.3% to 8.4% a year, no better
- Shorting diluters (S-1, 424B3, EFFECT and similar filers): they trail IWM by 7% to 19% in six months, but 54 hedged books made -6.2% to 3.6% a year after borrow, costs and squeezes
- Spin-offs (193 since 2010): +7.5% over IWM in months 2 to 12, t 1.8, and -4.8% for the 2010 to 2014 ones
- 12-month momentum, dead names included, cap $300m+: top tenth +2.2% a year over IWM, t 0.7
- 52-week high: nearest stocks +1.9% a year over IWM before costs
- Weekly reversal: biggest losers +5.3% a year over IWM before costs (t 1.4) with the whole book replaced weekly, so costs take it
- Insider buying breadth as a market timer: SPY +2.1% in the 21 days after the highest readings against +1.0% after the lowest; not enough to trade alone
- Following 128 SEC filing types long: none gave a tradable gain; tender-offer gains in the first pass came from stale prices
- Shorting every IPO into lock-up expiry without a size or gain filter: 1.4% a year at 10% a trade (15 sessions before, cover on day 180)

### events
- Short through a deeply negative funding stamp: the price falls by the rate within one minute. Below -1.5% a stamp, +0.36% a trade is left after 0.30% cost (1,338 trades), about zero at 2x cost.
- Stablecoin and staked-coin depegs, resting bids 5% under fair on 23 pairs that filled: 153 fills, +1.8% each, UST -74%. About 3% a year on the cash tied up.
- Buying IDX unusual-market-activity notices: -3.5% on the next session (513 events, t -9.3). Useful as an avoid flag.
- Buying IDX suspension releases: -4.9% in 3 sessions (276 events, t -5.8). Useful as an avoid flag.
- IDX takeover, tender, rights, merger and buyback titles: no class beats cost reliably from 5 to 60 sessions; takeover -3.7% after 20 sessions (105 events), rights plan -4.6% (171).
- IDX interim audit flag from the monthly ratio table (2021-26): -2.0% excess after 60 sessions for first-time audits. It is public about two months too late.
- IDX new listings bought after listing: no age pays; from day 121 they lose 7.8% in 20 sessions (194 events). First-day close averages 18% above the offer price (345 listings), but that needs an allotment.
- IDX dividends bought at the ex-date open, yield above 10%: -6.3% in 5 sessions (72 events, t -7.4).
- Long Asian holiday closures through US-listed ETFs: +0.8% in the 3 days before, +0.3% over SPY, about 5 events a year.
- Pre-holiday effect on 20 stock indexes and gold: mostly gone since 2015 (IHSG +3 bp, US +12 bp a day).
- Lebaran on the IHSG: +0.1% in the 20 sessions before, since 2010.
- Year-end window dressing on the IHSG: +1.2% in the last 5 sessions, up in 94% of years since 2010. Real, but one small trade a year.
- Not run: Binance Alpha to futures listings (the shorts lab owns new perps), FTSE reviews (no free dated list), LQ45 changes (dead in round 18).

### options
- Long calls as limited-loss leverage on the trend signal (modelled prices): -5% to +1% a year, against 21% a year for the perpetual with the same signal
- Short VIX futures with term-structure gates, 270 versions on real settlements: rolling 3.8% a year since 2012 and -1.8% a year since 2019, against 14.5% for SPY since 2012
- Cboe option-selling indexes (real index levels) since 2007: PUT 7.1%, BXM 5.9%, iron condor 0.9% a year, against 10.6% for SPY
- Naked 7-day straddle selling when DVOL is high: 23% a year on real trades but a 66% drawdown
- V36 weekly condor re-priced on real trades: +0.022R a trade over 330 trades (t 1.1), -0.097R in the never-tested 2019-07 to 2021-03; +0.15R is needed for promotion
- Term-structure slope (7-day over 35-day IV) as the signal: 3.9% a year rolling once only Thursday's data is used
- Skew, smile curvature and 7-day implied minus realised volatility: no consistent split of trades across both halves (up to 2022, from 2023)
- Cheap crash puts (10-delta, 28 days, always bought): -0.24% of spot per trade
- Buying straddles in low DVOL with daily delta hedging: -2.9% a year; the gain comes from multi-week moves, not daily swings
- Month-end expiry drift: BTC -0.43% and ETH -0.51% in the 8 hours before expiry (t -2.9 and -2.7), but only about 4% a year after costs and one of 44 windows read
- Low against high volatility straddles on 17 Cboe volatility indexes (modelled): right direction in 12 of 17, but buying in low volatility rarely made money outright

### macro
- 30-year auction trade on the years round 18 left unread (2018-26): long TLT after the auction Sharpe -0.49, short before and long after 0.03; short before alone 0.51, in years when bonds fell. 10-year auctions: IEF both sides -0.20
- Calendar spreads (52 versions of trend, carry, basis momentum and always long): nearly all negative after costs, always-long all markets -0.48; most have no edge before costs either
- Overnight index, gold and silver sessions at futures costs: Sharpe 0.51 against 0.48 for simply holding; best filter (above the 200-day average) 0.79, but 0.26 at 2x costs
- Month-end rebalancing as a book of its own: rolling Sharpe 0.49 since 2000, -0.03 since April 2024, about -14% in 2026; kept only as a small sleeve in the mix
- CFTC positions: fading speculators -0.34 since 2000, following their 4-week change -0.39; one-year hedging pressure 0.63 but 0.46 correlated with the trend-carry book
- Rupiah: USD, SGD, AUD or JPY against an IDR deposit, best Sharpe 0.20 of 16 versions; timing gold in rupiah at best 0.03 against 0.35 for holding it
- Oil, gas and gold calendar effects (weekday, day of month, month; 15 walk-forward versions): best is gasoline weekday, 0.50 for 2000-24 but 0.12 since 2018
- Value over 5 years: Sharpe -0.32 since 1980; one-week reversal -1.14, cross-market one-week reversal -1.87, same-month seasonality 0.04
- Pooled ridge regression on all forecasts: Sharpe 1.10 to 1.11 since 2000, no better than the simple weights, and 0.30 to 0.42 since 2016
- Letting January pick only the best one or five rules: Sharpe 0.70 to 0.76 for 2000-24 against 1.08 to 1.27 for spreading over many

### frontier
- Picking Hyperliquid vaults on past results (3,235 vaults, dead ones included): 0 of 66 ranking set-ups made money; the yearly choice lost 24.1% a year.
- Betting against losing vaults: the worst fifth by drawdown loses about 13% a month, but fading their daily positions lost 12.9% a year after costs (126 vaults with usable trades). Their losses look like leverage and trading costs, not direction.
- Picking Hyperliquid wallets (1,500, 62% lifetime losers): yearly choice -24.2% a year. A calm-and-rising filter made +28.8% on paper, but with the best 5 wallets flat it is +6.4%, and copying positions daily on Binance made +0.4%.
- Copying past Polymarket winners: past winners beat past losers in raw cents in all four half-years (+1.8 to +3.9c against -0.9 to -3.6c an order), but the top 50 made -2.8% to +1.0% a bet after costs.
- Kalshi: all 18 buy-at-the-ask buckets lose (-0.2% to -57% a bet). Resting orders selling long shots made between -2.3% and +1.3% a bet; filled orders won 89% against 93% for unfilled ones.
- New DEX coins (2,020 followed live, no survivor filter): bought 5 to 60 minutes old, -16% to -35% a trade after costs. One evening only.
- Binance stock perps (260 downloaded, 247 stock names tested): the crypto Flow Book rule lost about 3% to 27% a year; one-day reversal averaged -20% a year net after repairing share splits.
- The same reversal on the US shares, 2013 to 2026: all 16 versions negative after costs, -1% to -31% a year.
- Stock perp funding gap, Binance against Hyperliquid (26 matched pairs): -0.3% to -9.6% a year in all 8 versions.
- Stock perp pairs: EWY against KODEX200 made about +21% a year, but KODEX200 trades only $0.1M a day; other Korean pairs faded or lost.
- Korea funding carry (short SK Hynix, long its ADR): +29% a year over 5 months, 22 points of it price; Hynix 30-day funding has since turned negative.
- Weekend drift in stock perps: +0.31% a weekend before about 0.16% cost, t 2.05, 46 weekends.
- Coin fees, revenue, DEX volume, stablecoins and TVL as picks: best Sharpe 0.93 of 56 tries and 0.14 in 2026; buying coins cheap on fees or revenue lost 0.5% to 9% a year.
- Best-paying stablecoin pools (25 pools over $10M): +9.5% in 2025 and +6.6% in 2026, with vanished pools missing from the list, so this flatters.

### autopsy
- Reverse the paper trades: 203 intraday limit plans go from +0.13R as planned to -0.32R reversed (t -3.5). Reversing the 46 ICT Sweep trades gives +0.07R (t 0.3), almost all from one day.
- Market order instead of a resting limit: 226 of 258 unfilled intraday orders ran to target without filling, yet buying all 458 plans at market gives 0.00R.
- Maker fees on the paper trades: +0.15R against +0.13R, about 1,600 USDT over the whole ledger. It does not make a losing plan win.
- Far targets or a 72-hour hold: shorts +4.99R and longs -6.90R per plan. This is the market falling that week, not selection; the picks beat other coins in the ledger by only 0.2% (longs, t 0.4) and 0.9% (shorts, t 1.6) after 24 hours.
- Skip bad hours, keep order-block shorts: paper showed -0.59R at 04-08 UTC and +0.68R for order-block shorts. On 707,093 past plans the hour effect vanishes and order-block shorts make -0.12R a fill.
- FINDING 1 on history, trade only the side that is winning (swing limit plans, slot book): 96 of 96 versions positive but median Sharpe 0.5. Rolling 2021-26 +6.1% a year, Sharpe 0.37, drawdown 39.5%, years +50/-2/+14/-13/+5/-8. The scoreboard adds nothing over plain alt-index momentum.
- FINDING 2 on history, a walk-forward boosted-tree model choosing which plans to take: intraday top tenth +0.02R (t 0.7) against -0.10R for all plans, 2022-26. Swing top tenth +0.13R (t 0.9). It mostly learns to avoid tight, expensive stops.
- Fade or follow the hourly crypto forecast: live alts 4h calls made -24 bps each (t -2.5, 15 days), but over 2024-26 the best fade version is a standing alt short. Rolling Bitcoin choices lost 21% in 2025 and 17% in 2026.
- A coin's own virtual stop-outs or wins as a signal: the next 7 days differ from other coins by 0.4% at most, under the cost of a hedged trade.
- Share of virtual trades stopped out as a market-timing signal: best Sharpe 0.61 of 23 features, and that one lost in each of 2024, 2025 and 2026.
- IDX leaders book filled at the signal day's close: buying adds about 1.1 points a year (12 of 12 versions, t 2.4) but needs a fill in the 16:05 session that daily data cannot prove. Selling at the close looked worth +2.3 points until limit-down closes were blocked, then cost 0.8. An execution tweak, not a strategy.

### wildcard
- US tax-loss rebound: one grid corner showed +5.9% in 5 sessions with t 3. Chosen each December from earlier Decembers it made +1.4% a December (t 0.3), and -1.5% without 2020. 4,536 cells.
- Preferred-share snapback: 23% to 35% a year on shares alive today, 6% to 19% a year with worst falls of 57% to 97% once 1,248 dead preferreds were put back.
- IDX Rp 50 floor: stocks leaving the floor lost 4% to 5% a trade on average; volume spikes at Rp 50 lost 12% to 18%. The floor does not protect the buyer.
- IDX contagion network: laggards of a moving group trail the average stock by 0.6% to 1.5% over 20 sessions; a stock's own momentum is stronger than its group's.
- Korean crowd on coins (Upbit share, premium, volume spike), 54 versions: nearly every rolling chain is negative; the best fact averages Sharpe -0.95.
- 18 odd coin facts (sleep signature, Benford digits, path entropy, time zone, unit price, weekday memory): best rolling Sharpe 0.52, about +6% a year; most are below zero.
- A-H pairs: the best version made about 11% a year gross and about zero after 0.25% a side in Hong Kong costs; mostly negative since 2019.
- Single-stock leveraged ETF overnight fade: -0.38% a trade in 2024, -0.21% in 2025, +0.27% in 2026; no stable sign.
- Closed-end funds bought the same day on a guessed NAV: 1% to 4% a year on 2024-26, against 12% to 15% for waiting for the real NAV and the next close.
- Discount Snapback with market risk sold off through SPY, TLT and HYG: 12% to 13% a year, Sharpe 0.85 to 0.98, worst fall 38% to 51%; worse than long only.

## Related
[[Decision Log]], [[2026-12-22 Strategies round 18]], [[Crypto research ledger]], [[IDX research ledger]]
