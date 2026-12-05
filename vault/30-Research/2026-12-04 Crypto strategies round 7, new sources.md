---
type: research
tags: [research, crypto, backtest, protocol, basis, listing-age, relative-value]
source: claude
updated: 2026-12-04
---
# Crypto strategies round 7: new sources only

Rassam, 2026-12-04: "improve all of the F rated strategies in crypto, also improve all of the already C or better ones. do
anything and everything. you are allowed to spawn subagents for this. create new ones if needed, add/delete
confluence/gates, think out of the box." He was told first that [[2026-12-04 Crypto strategies round 6, brute force]]
had just searched about 351,000 versions of every current family and that its holdout is spent for them. Of three
options he chose **"New sources only"**: test families no earlier round tried, leave the old strategy files alone, and
send survivors to the forward bot. Forecast given before the go: about the size of round 6; most likely 0-1 new
candidates at grade C, which would earn a forward test, not a live edge; B with a win rate above 60% unlikely.

## Starting point (app grades, read 2026-12-04 from `grade.strategy_grades()`)

| Grade | Strategy | Status |
|---|---|---|
| A | Crypto Trend Donchian (v1) | retired (today's top 40 only; lost point-in-time, D-138) |
| C | Crypto Squeeze Breakout, Crypto Trend Donchian v3, Crypto Crash Rebound v2 | retired (D-150) |
| D | Crypto Crash Rebound v3 (round 6 F1) | idea |
| F | ICT Sweep CISD POI v1-v5, ICT Sweep + FVG (example), EMA Pullback (example), Crypto Trend Donchian v7, Crash Rebound v3 (round 6 F2) | retired or idea |

These files are not searched again: round 6 says "Do not re-run these searches on 2017-2026 data." No live crypto
strategy exists since D-150; the bot places only limit plans.

## Protocol (written before any search agent started)

**Three searches at the same time, one per new family.** Each version may be long or short (only IDX is long-only),
on any bar size from 1h to 1d, with any confluence, gate, stop, target and exit (managed exits beside the plain version,
every time).

| Search | What is new | Model | Prior evidence it must beat |
|---|---|---|---|
| basis | the perp's premium over its index (`premiumIndexKlines`) and the perp-spot price gap, from data.binance.vision (checked 2026-12-04: monthly 1d and 1h files exist from 2020) | Opus | funding extremes paid only in 2022 (round 4); the funding filter added nothing (round 2) |
| listing | a coin's age since its first Binance spot or perp listing, and what new listings do over their first months | Sonnet | shorts made money only in bear months (rounds 2, 4, 6); pumps fail (2026-11-28) |
| relative | relative value between two coins or a coin and its peer basket (spread z-score, cointegration, ratio breaks), traded on one leg | Sonnet | cross-sectional momentum (`xrank`) added nothing (round 2) |

A fourth agent (the Strategy Lab's edge critic) attacks every finalist before the holdout look, only if there is one.

**Windows, fixed now (same as round 6):** training from the start of data to 2022-06-30; a gap of the version's longest
hold (at least 30 days); validation 2022-08-01 to 2024-06-30; holdout entries 2024-07-01 to 2026-11-27. **No agent
loads, prints or scores any bar from 2024-07-01 on.** The main session looks once at each frozen finalist. These
families never touched the holdout, but the months themselves have been looked at many times, so a pass earns a
forward test, not a claim of edge.

**Choosing (same bar as round 6).** Versions are built on training only; validation only picks survivors. Every version
is logged, failures included, and the count is reported. A finalist must, on validation: beat at least 95% of 200 random
draws in both the *any day* and the *same day* checks with the same exits; have a t-statistic of at least 2.5 on mean
R by entry day and be positive in each validation year; stay positive one parameter step away, without its best 3
coins and without its best 3 months, and at 2x costs; report how many of its trades overlap the parents' (Donchian v3,
Crash Rebound v2) and, for basis, the funding-extreme rules. At most 2 finalists per search.

**What the live app needs.** A finalist is written in the DSL (`docs/strategy-dsl.md`) with indicators under 499 bars.
A new input (premium, listing age, a pair's price) must be readable live from a free public source. The agent writes its
exact causal definition; the main session adds it to `src/` with a causality test before the holdout look. Agents
never edit `src/`, `config/`, `strategies/` or the vault. Crypto R:R rule: a fixed target below 2R is dropped by the
scan (D-109, D-110), so targets are 2R or more, or no target with a trailing exit.

**Reported beside each result:** win rate with its break-even win rate and trades a year
([[strategy-grade-and-winrate-bar]]), demo-account return and drawdown first ([[return-comes-first]]), and the average
net move a trade against the targets in [[trade-return-targets]].

**Holdout look and what may go live:** as in round 6. One look per frozen finalist on its point-in-time universe
(delisted coins included) at 1x and 2x costs with both random checks, then one app batch on All Binance perps with the
clean filter. A finalist graded C or better there with a positive point-in-time holdout at 2x costs goes to the forward
bot at `backtesting` status. No gate, cost, grade rule or window changes.

Code: `scripts/research/crypto_round7/<search>/`. Logs: `data/results/research/crypto_round7/<search>/`.

## Forward-test stop-out study (Rassam's addition, 2026-12-04)

Rassam, after the searches started: "also learn from forward tested positions with that strategy. most of the time, they
get stopped out because of SL hunt, and liq, and not following the 0.618 eql and 0.75 price". Read as: stops swept just
past liquidity (equal lows, EQL; equal highs for shorts), liquidations, and entries not at the 0.618 / 0.75 retracement.
The 0.5 level (equilibrium) was tested too, in case "eql" meant that.

Method (`scripts/research/crypto_round7/forward/forward_stops.py`, results in `data/results/research/crypto_round7/forward/`):
every closed paper trade of the bot's level-limit plans (153, 2026-11-30 to 2026-12-04) and of ICT Sweep CISD POI (42),
replayed on 5m bars, plain (no managed exits), from the scan time: the fill at the limit before expiry and before the
target prints, then stop or target; a bar holding both counts as the stop; unfilled = 0R; fees scaled to each version's
risk. The plain replay agrees with the ledger on win or loss for 94% (level limits) and 98% (ICT) of trades. EQL = 2+
confirmed 2-bar 1h pivots within 0.1 ATR. Impulse leg = last confirmed 1h swing within 48 bars to the extreme since.

| | Level limits (153) | ICT Sweep CISD POI (42) |
|---|---|---|
| Full stop-outs | 87, stop median 1.02 ATR(1h) | 34, stop median 1.70 ATR |
| Target printed within 48h after a full stop | 32 (37%); price went a median 0.69R past the stop first, 13 within 0.5R | 6 (18%) |
| EQL pool within 2 ATR past the stop | 56 of 87 stopped, 43 of 66 others: the same share | 17 of 34 stopped, 6 of 8 others |
| Plain replay, R a trade | +0.105 (59 wins) | -0.402 (7 wins) |
| Stop +0.5R / +1R / past the EQL (paired vs plain) | -0.032 / -0.054 / -0.057 (SE 0.065-0.080) | +0.014 / +0.145 / -0.039 (SE 0.095-0.160) |
| Limit at 0.5 / 0.618 / 0.75 of the impulse leg | -0.061 / -0.128 / -0.146 (SE 0.12-0.14); fills 114 / 99 / 86 | -0.156 / -0.143 / -0.137 |
| Limit at 0.5 / 0.618 / 0.75 of the zone | -0.089 / -0.122 / -0.168 (SE 0.08-0.11) | no zone on market entries |
| The ledger (bot's protect exits) vs plain | **-0.086 ± 0.038** | -0.035 ± 0.068 |
| Liquidated | 0 | 0 |

What it says, on 4.5 days and one market regime (a hypothesis list, not a result):
- **Stop hunts happen** (37% of level-limit stop-outs saw the target later), but the sweep usually ran further than a
  plausible wider stop: widening it or parking it past the equal lows gave more wins and less R. EQL near the stop was
  as common on winners as on losers.
- **Deeper entries at 0.618 and 0.75 did worse**, and worse the deeper: fewer fills, and the ones that fill keep going.
  0.5 was the least bad. None of the differences is outside noise.
- **The only difference outside noise:** the bot's protect exits (a third off and break-even at +1R, D-135) cost the
  limit plans about 0.086R a trade against holding to the 2R target, 2.3 standard errors. That is the "hunt" these data
  show: break-even stops taken out before the target. Not changed: 153 trades in 4.5 days is too little to set a rule,
  and round 6 found managed exits neutral on history (mean 0.000R over 120 pairs). It needs a historical test of the
  limit plans themselves, which have never been backtested.
- **ICT Sweep CISD POI loses with any stop or entry tried here** (-0.26R a trade at best), as round 6 found on history.
- **No liquidation:** the broker picks leverage so liquidation sits past the stop (D-108). Liquidation cascades as the
  cause of the wicks were not measured.

## Results

### Basis search (Opus, about 992,040 versions): one finalist, a short
Code `scripts/research/crypto_round7/basis/`, logs `data/results/research/crypto_round7/basis/`. Premium-index 1h klines
for 295 perps, 2020-01 to 2024-06 (7,440 monthly files, 203 MB, `data/cache/binance_vision/premium_1h/`). The fast
simulator matched the real engine on 11,683 trades (max 3e-15R). 11,841 versions passed training, 8 the fast
validation screen, 1 every check.
- **F1, Crypto Basis Fade v1** (`finalists/basis-1.yaml`, sha256 `b07fdc1a…`): short when `roc(close, 7) > 15`,
  `basis(1 / 24) > 0.1` (the day's last hour at a premium) and `btc('close <= sma(close, 50)')`; stop 2.5 ATR, 2R,
  half at 1R and break-even, 7-day time stop; point-in-time top 250. Validation: 21 trades (20 entry days), 81% wins
  (break-even 38%), +0.384R, t 3.26, 2x costs +0.362R, demo +8.3% / -1.0%, beats 100% of both random draws, all 11
  neighbours positive, without best 3 coins +0.272R, best 3 months +0.298R. Training 196 trades +0.133R, 2020 negative.
  Fails on the top 100 (10 trades, t 1.55). The app grade would be D (under 30 out-of-sample trades).
- **Against funding:** on F1's 20 signal days `funding(1)` sat at the 0.01% floor or below; a funding twin takes none of
  its trades. All 69,120 funding-extreme short versions failed training.
- **Best non-finalist:** a premium-momentum long (523 trades, +0.41R, t 3.35) beats only 90.5% of same-day draws, takes
  no trade in 2022 and is -0.04R without its best 3 months (the late-2023 alt rally).
- **Rassam's levels on F1:** stop past the equal highs +0.369R (plain +0.384R); a limit at 0.618 or 0.75 fills 9 of 24
  plans, +0.027R a plan.

### Listing search (Sonnet, 82,171 versions): one finalist, a short
Code `scripts/research/crypto_round7/listing/`, logs and `COMMANDS.txt` in `data/results/research/crypto_round7/listing/`.
434 spot pairs (63 delisted before the cut), 320 with a perp.
- **F1, Crypto Listing Decay Short** (`finalists/listing-short-1.yaml`): short a down day on a coin 10 to 24 days past
  its first Binance spot bar, coin with a perp; stop above the 5-day high (at least 5%), 2R, half at 1R and break-even,
  60-day time stop. Validation (real engine): 120 trades (62.7 a year, 60 coins), +0.246R, 63.3% wins (break-even
  51.1%), PF 1.65, t 2.63; 2022 7 trades +0.68R, 2023 55 +0.25R, 2024 H1 58 +0.19R; random 99.5% / 100%; 9 neighbours
  positive; without best 3 coins +0.18R, best 3 months +0.15R; 2x costs +0.191R; demo +32.2% / -5.4%; real funding
  received +0.43% a trade; overlap with Donchian v3 and Crash Rebound v2 0%. Average net move +2.45% a trade, well under
  the 10-15% swing target. Weak spots: training only 77 trades (t 2.14); one pass out of 821 validated versions.
- **Long side:** none of 584 validated longs passed. Age gates on the parents failed (t 1.4-1.8).
- **Rassam's levels on F1:** stop past the equal highs +0.222R (plain +0.248R; a pool qualified on 4 of 121); a limit at
  0.618 fills 38 of 281 plans, -0.005R a plan; at 0.75 -0.002R.

### New DSL inputs, added before any holdout look (2026-12-05)
`basis(n)` and `listing_age()` in `src/edgewise/strategies/expr.py`, documented in `docs/strategy-dsl.md`, timing
tests in `tests/test_basis_listing_age.py` (they fail on a version that reads one bar ahead) and in the engine's general
causality list. Parity with the research twins: the app's REST premium equals the archive on ETH and SOL for 2023-H1
(max difference 0; the archive misses one day the REST has); `listing_age()` listing starts equal the research panel's
on 430 of 434 coins (3 old differences: BCC, VEN in 2018, NBT; 1 delisted pair has no REST history). A first version
counted from the first-ever spot bar and missed 8 relistings, so the app now uses the same 2-day relisting rule.

### Edge critic, before any look (2026-12-05)
The Strategy Lab's edge critic re-ran both finalists in the real engine on bars cut before 2024-07-01 (same numbers).
- **Basis Fade v1: reject on merit.** Its t of 3.26 is about the best one would expect by chance from the 11,796
  training survivors. Their validation t averages -0.13 with sd 1.06, t ≥ 3.26 appears 8 times against 6.6 under pure
  noise, and training t predicts validation t at r = 0.11. The 8 screen passers are only 2 rules. Before 12 of the 21
  entries the 24-hour premium was negative, so "crowded longs" does not explain it. Training R comes from May and
  November 2021 (22.6 of 26R). Without the BTC filter it loses (training -0.159R, t -3.55). Same rule without the basis
  condition: 655 trades +0.059R. Lookahead, costs and live data hold.
- **Listing Decay Short: ready.** In the real engine, training is 74 trades +0.142R, t 0.95 (the +0.30R came from the
  fast simulator). 7 of the 120 validation trades are trading halts on old coins (BNX, CVC, FTT, STRAX) that the 2-day
  gap rule counts as new listings; without them +0.222R on 113. Shorting every day at age 10-24 loses (-0.038R, 196
  trades), and the down-day rule fades smoothly with age (+0.084R at 25-39 days, -0.159R at 200-214), so the trigger
  matters and 10-24 days is the best spot on a smooth curve. Fix after the look only: a halt on an old coin must not
  reset `listing_age()`.

### Relative search (Sonnet, 180,989 versions): two finalists, both long
Code `scripts/research/crypto_round7/relative/`, logs `data/results/research/crypto_round7/relative/`. 1,770 candidates
validated; the real engine matches the simulator on every finalist.
- **F1, coin vs ETH breakout** (`finalists/relative-1.yaml`): the coin's price in ETH at a 100-day high, close within 3%
  of its 20-day high and in the top half of the day; stop 4 ATR, 2R, exit when the ratio falls 20% under its 50-day
  high, 30-day time stop. Validation 419 trades, +0.228R, 43.4% wins (break-even 30.7%), t 3.35, demo +27.5% / -7.6%.
  Needs a new input, `pair("ETHUSDT","close")`.
- **F2, laggard vs BTC rebound** (`finalists/relative-2.yaml`): `zscore(close / btc("close"), 180) < -2`, BTC above its
  50-day average, close in the top 40% of the day; stop 12%, 2R, exit when the z-score is back above 0.5, 30-day time
  stop. Validation 508 trades, +0.586R, 58.3% wins (break-even 35.8%), t 4.34, 2x costs +0.515R, demo +24.9% / -22.2%
  (2024 H1 -19.0%). No new input.
- Both carry market direction: trades held while BTC fell lost (-1.5% and -5.1% a trade). Shorts: none of about 70,000
  reached validation. Rassam's levels: a stop past the equal lows and 0.618/0.75 limits do not help either finalist.
- **Edge critic:** F1 **reject**. 73% of its entries open inside a Donchian v3 position, whose 2025-26 result is already
  known (-0.104R, round 4). Without the ETH rule a plain near-high breakout makes +0.108R on 3,670 trades, and the ETH
  rule adds +0.063R (t 1.14). Without its best 3 episodes: -0.09R. F2 **ready after one fix**. Its z-score of 2.9
  within its family is about the expected best, but the core rule holds without the tuning (+0.362R on 888 validation
  trades without the BTC filter). It beats the same-day pool by +0.24R a trade (t 2.56 by day) in 7 of 7 episodes;
  about 60% of its R is market timing; its drawdown of 29.9% fails the 25% gate (grade capped at C).
- **Decided:** F1 gets no holdout look. Its look would not be an independent test, and the ETH ratio adds nothing
  measurable. F2's fix: the critic asked that the demo account's order for same-day signals be set before the look.
  The app's rule already sets it (`batch.demo_account`: same-time entries in symbol order) and stays the grade; changing
  it would change a grade rule.

### Holdout looks: what each look reports and what passes, fixed before looking (2026-12-05)
One look per frozen finalist (sha256 logged in `data/results/research/crypto_round7/looks.json` before any number is
computed; a second look is refused). Each look covers point-in-time top 250 with delisted coins, entries 2024-07-01 to
2026-11-27, at 1x and 2x costs. It reports both random checks, t by entry day, each year, the results without the best
3 coins and the best 3 months, and the demo account. The protocol's bar for the app batch stays as written above.
- **Basis Fade v1:** also the critic's control, same-day draws from the same rule without its `basis(...)` condition.
  On validation those draws average +0.136R and F1 beats 97.5% of them. Because the critic rejected it, F1 goes to the
  app batch only if the 2x-cost holdout is positive **and** it beats at least 95% of those no-basis draws; otherwise the
  premium adds nothing and it is the BTC-downtrend short already known. Expect about 25 trades, so an app grade under C
  on trade count alone is likely.
- **Listing Decay Short:** the frozen spec is the result. Also reported: the result without halt-reset trades,
  "short every day at age 10-24" and "short up days at age 10-24" as controls, results by quarter, and real funding.
- **Relative F2:** also the same rule without its z-score condition as a same-day pool, with its edge per trade, per
  entry day and by episode at 1x and 2x costs; the demo account over 200 random orders of same-time entries (5th, 50th
  and 95th percentile, information only); the drawdown against the 25% gate; and R when BTC fell over the hold.

## Holdout results (one look each, 2024-07-01 to 2026-11-27)

### Basis Fade v1: fails
Point-in-time top 250, 2.4 years (`data/results/research/crypto_round7/basis/holdout/basis-1.json`, trades beside it).
34 trades (33 entry days), **-0.309R**, 32.4% wins, PF 0.37, 2x costs -0.330R, t by entry day -2.47, demo **-10.1%**
(-10.2% drawdown), app grade F. By year: 2024 H2 +0.039R (5 trades), 2025 -0.228R (10), 2026 -0.444R (19). Beats
0.5% of any-day and 0% of same-day draws. The critic's control, the same rule without its premium condition, earns
+0.079R on the same days, and F1 beats none of those draws. The premium condition picked worse shorts, not better
ones: the critic's "chance survivor" reading holds. **No app batch; it does not go live.**

### Listing Decay Short: holdout passes; the app batch cannot grade it as built
**Point-in-time holdout** (top 250 with delisted coins, `data/results/research/crypto_round7/listing/holdout/`):
239 trades (99 a year, 140 coins), **+0.201R**, 61.5% wins (break-even 51.3%), PF 1.52, **2x costs +0.156R**, t by
entry day 2.51; 2024 H2 +0.166R (47), 2025 +0.203R (153), 2026 +0.235R (39); 9 of 10 quarters positive (2025 Q2
-0.072R); without best 3 coins +0.168R, best 3 months +0.113R; demo **+27.9% / -5.6%**; average net move +5.9% a
trade. The app's grade function with the holdout as out-of-sample and the years before as in-sample: **B** (score
76.2, all 6 gates pass). Real funding: median +0.015% received, but the mean is -2.1% of notional (38.8% of trades
paid; a few extreme rates on new perps), +0.167R with real funding instead of the flat cost. No halt-reset trades.
**Controls:** shorting every day at age 10-24 earned +0.129R (335 trades, t 2.18) and up days +0.121R in the holdout,
unlike validation (-0.038R and -0.097R). The finalist beats 100% of both random checks against all coin-days, but only
74% of same-day draws from the every-young-day control (6% of any-day draws on the same coins). Over 2024-26, shorting
new listings in general paid; the down-day trigger added about +0.07R a trade on top, within noise.
**App batch, All Binance perps, clean filter:** 4 out-of-sample trades. The batch splits each coin's own bars 70/30 by
time, and a listing-age trade always falls in a coin's first weeks, so nearly every trade lands in-sample by
construction. The in-sample side: 362 trades, +0.222R, 62.2% wins, PF 1.58, drawdown -6.9%, mixing the design,
validation and holdout years. Fixed before running: one more batch from 2024-07-01 (rules unchanged), whose in-sample
side is the listings of 2024-07 onwards on the coins the live scan trades. It is read as information; the grade rule
does not change, and whether this finalist goes to the forward bot is Rassam's decision.
That batch: 213 in-sample trades (the 2024-07 onwards listings), **+0.236R**, 63.8% wins, PF 1.65, drawdown -6.9%;
the same 4 out-of-sample trades. Today's perps leave out the delisted coins, which helps a short, so this is the
harder test. Reports: `vault/40-Backtests/2026-12-04 Crypto Listing Decay Short (from 2018-01) BINANCE All Binance
perps swing.md` and `(from 2024-07)`. Both batches ran after `listing_age()` was changed to count from the first
listing only (above); the point-in-time holdout had no halt-reset trade either way.

### Relative F2, laggard vs BTC rebound: fails
`data/results/research/crypto_round7/relative/holdout/relative-2-look.json`. 721 trades (299 a year), **-0.385R**,
22.6% wins (break-even 36.2%), PF 0.52, 2x costs -0.436R, demo **-36.4% / -45.9%**, grade F. 2024 H2 +0.624R (116),
2025 H1 **-0.913R** (351, 4.3% wins), 2025 H2 -0.861R (96), 2026 H1 -0.252R (37), 2026 H2 +0.521R (121). Beats 0% of
any-day and 18% of same-day draws; against the same rule without its z-score it adds -0.023R a trade (t -0.57). Trades
held while BTC fell: 532 at -0.830R. The validation edge was the 2023 alt rebound, and the laggards kept falling in 2025.

## Round 7 verdict (2026-12-05)
- **Basis Fade v1:** fails the holdout (-0.309R, grade F). **Relative F1:** no look (critic). **Relative F2:** fails
  (-0.385R, grade F).
- **Listing Decay Short:** the only survivor. Point-in-time holdout +0.201R (2x +0.156R), 61.5% wins, demo +27.9% /
  -5.6%, the app's grade function B on a date split; the live coins from 2024-07 +0.236R on 213 trades. Two cautions:
  in the holdout every short on a coin aged 10-24 days earned +0.129R, so most of the edge is "new listings fall", which
  can end when the listing market turns; and the app batch cannot grade it (per-coin split), so the protocol's "app
  grade C or better" cannot be read as written. Going to the forward bot is Rassam's call.
- **New DSL inputs kept:** `basis(n)` and `listing_age()` (causal, tested). `pair()` was not added (its finalist had no
  look).
- **Rassam's levels** (stop past equal highs or lows, 0.618/0.75 limits): worse or within noise on every finalist of
  every family, as on the forward-test trades.

## After the verdict (2026-12-05)
- **Rassam: "Forward test it".** Listing Decay Short is `strategies/crypto-listing-decay-short.yaml` at `backtesting`
  (note [[Crypto Listing Decay Short]]). Its app grade comes from a batch on All Binance perps with out-of-sample cut
  at the holdout start (`--oos-from 2024-07-01`): 217 trades, +0.234R, PF 1.64, 2x costs +0.185R, demo +32.3% / -5.1%,
  grade A. The scan reads coins with as few as 6 bars for it (`min_bars`). D-152.
- **Rassam: "Run it".** One Sonnet agent backtests the bot's level-limit plans (`screener/limits.py for_coin`) on
  2020-2026 with both exit styles and two controls: `scripts/research/crypto_round7/limits_hist/`. Result: intraday
  loses in every year, on both sides and in both exit styles; swing follows the market's direction, with no level edge
  ([[2026-12-05 Bot level-limit plans, 2020-2026 backtest]], D-157).
