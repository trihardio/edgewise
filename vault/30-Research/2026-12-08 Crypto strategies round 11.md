---
type: research
date: 2026-12-08
markets: [crypto]
status: done
tags: [research, round-11, crypto, positioning, open-interest, upbit, listing, funding, baskets, sizing, forward-test]
source: claude
updated: 2026-12-08
---

# Crypto strategies round 11 (2026-12-08)

Rassam, 2026-12-08: "im really not impressed by the round 10, it barely changed anything, and im very disappointed by
the result. do another round, though maybe strategize better and take different steps than before, since before didnt
really work. find a workaround, fully deep research analysis and understand everything. use all of the knowledge and
find new ones", with as many subagents as needed. Decision: D-177. Full tables: [[2026-12-08 Crypto round 11 design
and holdout]]. Everything tested before this round: [[Crypto research ledger]].

**Result in one line:** five families, 43 pre-declared versions, four holdout looks, none passes. No strategy is
adopted or changed. What did change: the reason the forward test disappoints is now measured (it has not yet traded
the one rule that passed), the size the evidence supports is measured (1% a trade, not more), and one bug that hid
four coins from [[Crypto Listing Decay Short]] is fixed.

## What was done differently from rounds 1 to 10
1. **The payer first, the rule second.** Each family names who is forced to trade (Korean retail at an Upbit listing,
   crowded leverage, funding payers, holders of diluting tokens, listing sellers) and uses data that shows them.
2. **Few shots.** 43 versions, against about 1.3 million in rounds 6 and 7, whose best result was chance.
3. **New data.** Binance's 5-minute open interest and long/short ratio files (219,275 coin-days downloaded for the
   point-in-time top 100 perps, 2021-12 to 2026-10), Bybit daily open interest and account ratios (535 perps, live and
   closed), Upbit notice timestamps to the second. Rounds 8 and 10 wrote "no free history" for open interest; that was
   wrong.
4. **Replication looks declared up front.** Where a published source reports a result on a window this project never
   read for that rule, the published rule was frozen and looked at once. Three families used this.
5. **Size measured**, on the trades that already passed.
6. **An independent checker** re-derived the results that change a decision, from raw bars, without the testers' code.
7. **A ledger** of all earlier work was built first (78 families, 26 with a positive number) and is now a vault note.

How it ran: four Sonnet scouts (ledger, data map with live probes of free sources, academic evidence, practitioner
evidence), then five Opus testers under one written protocol (`scripts/research/crypto_round11/PROTOCOL.md`), then one
Opus checker. Code: `scripts/research/crypto_round11/<family>/`. Results and each family's `report.md`:
`data/results/research/crypto_round11/<family>/`.

## 1. Korean exchange notices (11 versions, 1 holdout look): fail
The payer: Korean retail buying a coin the moment Upbit opens a won market. One 2026 study reports a median -17.8% over
7 days after the notice (n=170, spot prices, before costs). Short the Binance perp from the first 1h bar after the
notice.

- Design (before 2024-07): only 33 tradable events. With a 2 ATR stop every version loses (the stop sits 3% away, the
  pump is about +13%; 26 to 28 of 33 stopped). Without a stop: +6.76% a trade, 82% wins, too few events to pass.
- Holdout, the declared replication look (7-day short, no stop, 2024-07 to 2026-10): 112 trades on 105 days, **+2.34%
  at 1x costs, -5.08% at 2x**, 73% wins against a 69% break-even, t 0.78, -1.62% without the ten best coins. Fail.
- Why: the fade is real before costs (gross median +14.7%, 80% gross winners). Funding takes it back: shorts paid an
  average 6.6% of position a trade, 77% of trades paid, and SENT, LPT and HYPER paid at the -2% hourly cap (SENT
  -71.6% of position). 6 trades (5%) were liquidated at +100%.
- Speed: the pump is done in the first minute (+14 to +16%), flat to +3h, half gone by +24h.
- The Upbit listing window is now spent. A wide stop and a funding exit were thought of after the look: forward test
  only.

## 2. Listing structure (10 versions, no holdout look): the parent is not improved
Which listings decay, and can that raise [[Crypto Listing Decay Short]]'s return a trade without cutting the count?

- The parent reproduces trade for trade: design 182 trades, +0.223R (2x +0.183R), 60.4% wins, t 2.76.
- Day-0 volume front-loading, airdrop listings only, primary listings only, float under 20%, FDV above 1 billion USD,
  a funding guard, and three longer-hold exits: none beats the parent on the same listings (best paired difference
  +0.255R at t 0.80 on 57 trades) and every one lowers total R a year. Two published claims point the wrong way here:
  low float did worse as a short filter, not better.
- **Where the +0.2R comes from** (anatomy, description only): the young coin falling, not the down-day trigger. In
  2024-07 to 2026-10 a short on a random day of the same young coins made +0.271R against the rule's +0.204R. The 2R
  target and the 60-day time stop carry the profit (targets +1.4 to +1.5R, time stops +0.65R). Trades opened while BTC
  was above its 200-day average did better (+0.24R and +0.27R against +0.15R and +0.10R), a split, not a rule.
- Funding in 2024-26: shorts paid a mean 1.43% of notional, median 0%, 95th percentile 8.07%.
- About 14 of the 239 holdout "listings" are ticker renames (RNDR to RENDER, MATIC to POL, BNX to FORM and others);
  they earned +0.12R against +0.19R for the rest (checker).

## 3. Positioning: open interest and long/short ratios (10 versions, 1 holdout look): fail
The payer: the crowded leveraged side. First use of this data for a swing or basket rule.

- Top-trader continuation (the published claim): loses in all four forms, Sharpe -2.2 to -3.3 on 2023-01 to 2024-06.
- The published form itself (daily deciles), replication look 2024-07 to 2026-10: Sharpe 0.43 at 1x, -0.20 at 2x,
  t 0.66, drawdown -43.9%, -1.82 without the ten best coins. Its +25.2% is price -27.7%, funding +130.6%, costs
  -56.2%: funding carry paid back in costs. The source's own code trades the opposite sign to its text.
- Retail ratio as a contrarian weekly basket came closest: Sharpe 1.10 at 1x on Bybit (0.39 at 2x) and 0.92 on Binance,
  and about zero without the ten best coins (-0.08 and -0.02).
- Open-interest crowding basket: Sharpe -0.78. Open-interest flush long (1,841 trades): -0.025R.
- **The data adds little:** the top-trader account ratio ranks coins like the all-accounts ratio (rho 0.98); account
  ratios correlate -0.41 with 2-week momentum; the retail baskets' weekly returns correlate about 0.4 with round 10's
  funding and momentum baskets.

## 4. Baskets (12 versions, 2 holdout looks): fail
**A. Replication look on round 10's weekly funding tilt** (unread after 2024-06; two published sources disagree about
exactly that window). Frozen as round 10 wrote them, with liquidation of short legs added.

| Holdout 2024-07 to 2026-10, 122 weeks | 7-day tilt | Tilt + momentum |
|---|---|---|
| Sharpe 1x / 2x | 0.65 / 0.22 | 1.26 / 0.91 |
| t | 0.99 | 1.93 |
| Maximum drawdown | -42.2% | -21.9% |
| Sharpe without the ten best coins | -0.64 | -0.75 |

Both fail. Without the ten best coins both lose money in 2025 and 2026. The gain comes from a few long legs in small
coins that were crowded short around a squeeze or a delisting (ALPACA rose 6.7 times in two days in April 2025).

**B. Dilution book** (long BTC or old coins, short alts or young coins; design 2020-02 to 2024-06). The payer: holders
of tokens whose supply keeps growing. No version passes design; best Sharpe 0.69 (old against young alts with a
volatility target), and that falls to -0.03 without the liquidation cap on shorts.
- 2021 decides it: every version loses that year, -12.8% to -66.5%, with most short liquidations (102 of 194 in the
  monthly BTC against top-50 book).
- Young coins did fall more than random alts (99.5th percentile of random cohorts weekly), so the age effect is real
  as a relative fact. A hedged short of it still fails every gate.

## 5. Size and book (no new signal, no holdout look)
Asked: is the one passing rule simply traded too small? **No.**

- The strategy note's demo figure (+27.9%, drawdown -5.6%) skipped 80 of 239 trades under `risk.yaml`'s 5% open-risk
  limit and the crypto bucket, and booked equity only at exits. The paper bot skips those limits (D-108).
- Every signal at 1% of equity, marked daily: **+52.9% over 2024-07 to 2026-11 (+19.3% a year), drawdown -14.06%**, up
  to 20 positions open together, open risk up to 19.23% of equity (over 5% on 383 days).
- Sizing rule fixed before any number: the largest size whose 95th-percentile drawdown stays within 25% with the edge
  halved (block Monte Carlo by entry week, 10,000 paths, 2 years). It picks **1.0%** (23.6%; at 1.5% it is 33.9%).

| Risk a trade | Yearly return, typical | Drawdown, 1 path in 20 | Edge halved: yearly | Drawdown |
|---|---|---|---|---|
| 0.5% | +9% | 9% | +5% | 12% |
| 1.0% | +19% | 18% | +9% | 24% |
| 1.5% | +28% | 26% | +12% | 34% |
| 2.0% | +37% | 33% | +16% | 43% |
| 3.0% | +51% | 45% | +19% | 57% |

- [[Crypto Delisting Notice Short]]: no pre-declared size passes; at its file's 0.5% the halved-edge drawdown is
  30.1%. At 0.25% (run after the results) it is 16.3%.
- Both rules at the bot's sizes (1% and 0.5%) on 2025-01 to 2026-10: typical +52% a year, drawdown 24%; with the edges
  halved +22% and 36%. With the delisting short at 0.25%: +36% and 19%; halved +16% and 28%. The two barely move
  together (daily correlation 0.116). Most of the book's return is the delisting short, which failed its gate.
- Full Kelly on the holdout trades is 18.3% a trade (bootstrap 7.8% to 28.6%). It assumes one bet at a time; with 20
  correlated positions open, 3% already gives a 45% drawdown one path in twenty. See [[Kelly Criterion]].
- Yearly at 1%: 2024 H2 +5.0%, 2025 +38.2%, 2026 +5.4%.

## The independent checker
- Size claim: holds. All 239 trades rebuilt from raw spot bars; every R, exit day and exit reason matches. The account
  takes 238 (one coin already had an open short). Monte Carlo figures match within 0.2 points. The margin is thin:
  drawing only weeks that had entries gives 26.7% at 1%, past the 25% line.
- Korean funding cost: holds on 25 of 25 recomputed trades; SENT, LPT and HYPER paid hourly at the -2% cap.
- Baskets: the tester's sentence that ALPACA added "+55% of equity in one week" does not hold as worded (a 5% long on
  a 6.7 times move adds about +28%); the Sharpe figures are unchanged. Corrected in the family report.
- The bug fix below: one regression found and closed (a failed request for the perp's own name blocked the coin's own
  pair).

## What the paper forward test has measured so far
Read from the ledger on 2026-12-08 (`data/portfolio/paper.json`, 259 closed crypto trades): 196 intraday level-limit
plans (lose on history in every cell, stopped 2026-12-07, D-175), 44 ICT Sweep trades (retired 2026-12-04, D-150),
4 swing limit plans, 15 others. **None is a Listing Decay Short or a Delisting Notice Short trade.** The scan carries
both as live. The reason is the calendar: Binance's last spot coin listing before the rule went live on 2026-12-05 was
PREDICT on 2026-10-29 (its 10 to 24 day window closed 2026-11-22), then nothing until Monad (MON) on 2026-12-02. MON
is in the window from 2026-12-12 to 2026-12-26.

The bot would also trade the rule smaller than tested: it picks at most 60% of candidates and sizes 1.0, 0.6 or 0.3%
by confluence and the agent's confidence (`forward_bot.risk_pct`). The holdout result is every signal at 1%.

## Fixed: four coins hidden from `listing_age()`
`_spot_start` (`src/edgewise/strategies/expr.py`) stripped a "1000" or "1M" prefix before asking Binance for the spot
pair. Four spot pairs carry the prefix themselves (1000SATS, 1000CAT, 1000CHEEMS, 1MBABYDOGE), so the live rule never
saw them; round 7's test traded them (7 of 239 holdout trades). It now asks for the perp's own name first, then the
stripped name. Test in `tests/test_basis_listing_age.py` (fails on the old code). Live read after the fix: 1000SATS
2023-12-12, 1000CAT 2024-12-17, 1000CHEEMS 2025-02-09, 1MBABYDOGE 2024-09-16, 1000PEPE still 2023-05-05. All four are
past 24 days, so no trade was missed today.

## Why nothing passes: what the five families have in common
- **Funding is the market's price for an obvious short.** The Korean fade and the top-decile positioning short both
  show a real gross move, and the perp charges the short for it. A spot statistic is not a perp trade.
- **Ten coins.** Every basket with a positive Sharpe (funding tilt, retail contrarian) is flat or negative without its
  ten best coins. The return is a lottery on which small coin squeezes next.
- **Squeezes cap the short side.** Alts do bleed against BTC as a base rate; 2021 and single-coin squeezes take a
  hedged short's profit back. The positive dilution numbers exist only because a 1x isolated short cannot lose more
  than its margin.
- **A high win rate is paid for in the tail.** Korean shorts won 73% of the time and failed, because the break-even
  was 69%.
- The one rule that holds, [[Crypto Listing Decay Short]], is "young listings fall". Its size is already at the
  measured limit and its trigger adds little. More return from it can only come from more listings or a larger
  drawdown budget.

## Published evidence read this round (2023 to 2026)
No tradable positive reaches a replicated, net-of-costs grade. The best-graded results are audits that take effects
away. Read: a post-listing fade study of 470 Binance listings (week-one median -11.45%; a perp exists from day 0 for
17% of names); a preprint on Monitoring Tag shorts; a funding-rate study (1h continuation +11.4 bps a round trip in
2025-26, below this desk's 30 bps cost on alts, so not tested); trend with volatility targeting (Sharpe 1.57 claimed to
2025-03; recent net years +5.5%, +0.8%, -1.7%); Hyperliquid vault data (64% of 45,275 depositor wallets are down).
Nothing credible was found for liquidation spikes, stablecoin or ETF flow timing, Coinbase premium, on-chain valuation
timing, weekday or session effects, or meta-labeling in crypto. Full records with links and grades:
`data/results/research/crypto_round11/scout/web_academic.md` and `web_practitioner.md` (not in git).

## Open, Rassam's call
1. **Delisting short size:** cut `risk_per_trade_pct` from 0.5 to 0.25 until its forward test passes (recommended;
   the case against: halving its edge by shrinking winners instead keeps 0.5% at 24.3%, inside the line).
2. **Listing Decay Short in the bot:** take every signal at a flat 1%, outside the picker and the size tiers, so the
   forward test measures the rule that was tested (recommended). Today the bot picks a share and sizes 0.3 to 1%.
3. **Open-risk limit on paper:** the rule at 1% ran up to 19% open risk. Keep the paper exemption (D-108) knowing that,
   or cap open risk at 5% as `risk.yaml` says (then about a third of the trades are skipped and the result is the
   demo's +27.9% with -5.6%).

## Left open and not tested
- Fresh bars from 2026-11-28 are the only clean data left for any rule. Rule-specific unread windows after this
  round: the dilution book's 10 versions (2024-07 on), pairs and residual rules (round 9), unlock cliffs, pump round
  1's P1 to P3, round 6 ICT and trend, round 10's exit options.
- Korean notices with a wide stop or a funding exit; caution and delisting notices on Upbit (7 and 4 design events).
- The daily-rebalanced funding tilt one source pre-declared (a different rule from round 10's weekly one).
- The sign-flipped weekly top-trader book, the taker ratio, positioning outside the top 100, OKX and Hyperliquid
  positioning.
- True day-0 turnover against market cap, float and FDV beyond 72 covered trades: no free history of market cap or
  supply exists (CoinGecko and Coinpaprika cap keyless history at 365 days).
- Liquidation history: Binance's archive has none for USDT perps; Coinalyze needs a key; CoinGlass and Velo are paid.
- The bot's confidence tiers against outcomes; a halted short's real exit; ticker renames as a filter on the listing
  rule (they need fresh data).
