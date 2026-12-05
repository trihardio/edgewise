---
type: research
tags: [research, crypto, backtest, brute-force, protocol]
source: claude
updated: 2026-12-04
---
# Crypto strategies round 6: brute force on every crypto strategy

Rassam, 2026-12-04: "overall imrpove all of the crypto strategies. you are allowed to spawn any amount of subagents any
model, though be mindful. all of the strategies have to be atleast C or B, preferrably A". Told before the run that five
rounds (about 9.3M versions) found no other edge and that the 2024-26 months are already used, he chose the big
brute-force round over a lean one and a clean-up.

Earlier rounds: [[2026-11-28 Crypto strategy lab]], [[2026-11-28 Crypto strategies round 2, survivorship-free]],
[[2026-11-28 Crypto intraday, one more try]], [[2026-11-29 Crypto strategies round 3, managed exits]],
[[2026-11-30 Crypto strategies round 4, fewer stop-outs]], [[2026-12-03 Sniper limit entries and the bot guard]],
[[2026-12-03 Lower-timeframe confirmation entries]].

## Starting point (app grades, read 2026-12-04 from `grade.strategy_grades()`)

| Strategy | Status | Grade | Result behind the grade |
|---|---|---|---|
| Crypto Crash Rebound v2 | backtesting | C | Binance top 40 (today's list): 39 out-of-sample trades, +0.27R, PF 2.07; fails only `min_trades` |
| Crypto Trend Donchian v7 | backtesting | F | All Binance perps, clean filter: 972 trades, -0.06R, PF 0.93, 13.3% wins |
| ICT Sweep CISD POI v2, v3, v4, v5 | idea | F | BTC, ETH, SOL on 1h; scores 10 to 43 |
| Crypto Trend Donchian (v1) | retired | A | Today's top 40 only; lost in the point-in-time test (D-138) |
| Crypto Trend Donchian v3, Squeeze Breakout | retired | C | Today's top 40 only; v3 = v6 at 0.55% risk; Squeeze lost in the point-in-time test |

## Protocol (written before any search agent started)

**Three searches at the same time, one per family.** Each may change anything in its family: entries, confluences,
filters, exits (managed exits beside the plain version, every time), stops, targets, sides, coin size and timeframe.

| Search | Parents | Model | Universe and bars | Finalists at most |
|---|---|---|---|---|
| trend | Donchian v7, v1, v3/v6, Squeeze Breakout | Opus | point-in-time top 40 and top 100, spot 1d (2017-08 on); perps where funding or taker data is needed | 3 |
| rebound | Crash Rebound v2 | Sonnet | point-in-time top 40, top 100 and all perps, spot 1d and perps | 2 |
| ict | ICT Sweep CISD POI v2-v5 | Sonnet | BTC, ETH, SOL and the point-in-time top 10 perps, 1h and 4h (perps 2020-01 on) | 2 |

**New data allowed** (earlier rounds did not test these as filters): crypto breadth (the share of point-in-time top-100
coins above their own n-day average, from the cached spot bars), an alt basket against BTC, and total stablecoin supply
from DefiLlama's free API. If a source refuses scripts, it is dropped; no browser spoofing.

**Windows, fixed now:**
- Training: start of data to 2022-06-30. Gap: the longest hold of the version (at least 30 days).
  Validation: 2022-08-01 to 2024-06-30.
- Holdout: entries from 2024-07-01 to 2026-11-27. **No agent loads, prints or scores any bar from 2024-07-01 on.**
  The main session looks once at each frozen finalist.
- Why 2024-07-01: the app grades a batch on the last 30% of each coin's bars. The oldest Binance perps start in
  2019-09, so their 30% starts after 2024-10. The app's out-of-sample side therefore lies inside the holdout.

**Choosing.** Versions are generated and improved on training only; validation only picks survivors. Every version is
logged, failures included, and the total count is reported. A finalist must, on validation:
- beat at least 95% of 200 random draws in two checks with the same exits: *any day* (same coin, random day inside
  the rule's market filter) and *same day* (random other eligible coin, same entry day);
- have a t-statistic of at least 2.5 on the mean R by entry day, and be positive in each validation year;
- stay positive at nearby settings (each parameter moved one step) and without its best 3 coins and best 3 months;
- stay positive at 2x costs;
- be written in the app's DSL (`docs/strategy-dsl.md`), so the app batch, the live scan and the bot can run it. If
  it needs a new DSL function (crypto breadth, stablecoin supply), the agent writes its exact causal definition; the
  main session adds it to `src/` with a causality test before the holdout look. Agents never edit `src/`, `config/`,
  `strategies/` or the vault.
- use indicators shorter than 499 bars (the live scan loads 499).

Ranking among survivors: demo-account return first, then drawdown, then grade, then win rate, with trades a year
beside the win rate ([[return-comes-first]], [[strategy-grade-and-winrate-bar]]). The 100-trade floor stays.

**Holdout look (main session, once per finalist):**
1. The finalist, frozen, on the point-in-time universe of its search (delisted coins included), entries 2024-07-01
   to 2026-11-27, at 1x and 2x costs, with both random checks.
2. One app batch on All Binance perps with the clean filter (the coins the live scan trades). **This is the grade
   that counts.** Each parent is run there once too, for a like-for-like comparison. The survivorship-biased
   "Binance top 40" (today's list) batch is not used for new versions.

**What may go live.** A finalist graded C or better by the app batch whose point-in-time holdout is also positive at
2x costs. An improved version must grade no worse than its parent there and keep about as much demo-account return.
Every strategy keeps its real grade. **No gate, cost, grade rule or window changes. Retiring a weak strategy does not
count as raising it.** No holdout here is fully clean (rounds 3 and 4 used 2025-01 to 2026-10 for close relatives of
these families), so a pass earns a forward test, not a claim of edge.

## Results

### Rebound search (Sonnet, about 246,000 versions)
Code `scripts/research/crypto_round6/rebound/`, log `data/results/research/crypto_round6/rebound/`. Its fast simulator
matched `engine.run` trade by trade on 424 coins (v2: 1,475 trades, max difference 7e-15 R). Bar sanity: 1 flat bar,
no zero prices, 6 zero-volume bars (2018-19), 13 listing gaps. One slip: the agent printed v2's validation figures once
while reproducing its baseline; they were not used to choose.

- **What failed on design data:** shorts (blow-off fades, 58,034 versions; none held on validation), confluences (+0.00 to
  +0.01R), managed exits (neutral: mean difference 0.000R over 120 pairs), and v2 on the top 40, 100, 150 and all perps
  (it fails the same-day random check there, 81-92%).
- **The real finding of the search:** v2's rules, unchanged, pass every validation check on the point-in-time top 250.
  None of the new versions beat it there.
- **Finalists:** F1 `finalists/rebound-1.yaml` (week -30%, z-score < -2.5, 1 ATR target, 7-day exit, half off at 1R) and
  F2 `finalists/rebound-2.yaml` (60% under the 60-day high, RSI < 30, close in the upper 60% of the day, exit RSI > 45).

**Holdout, one look** (`holdout.py`, point-in-time top 250, entries 2024-07-01 to 2026-11-27, 2.41 years; looks logged
in `data/results/research/crypto_round6/looks.json`). v2 is the parent, shown for comparison:

| Version | Trades (/yr) | Entry days | Win % | R 1x / 2x | PF | Demo return / DD | t by entry day | Same-day random (beats) | Grade |
|---|---|---|---|---|---|---|---|---|---|
| F1 | 340 (141) | 95 | 62.4 | +0.050 / +0.037 | 1.23 | **-14.8%** / -19.6% | -2.27 | +0.061R (26.5%) | F |
| F2 | 721 (299) | 227 | 45.6 | +0.008 / -0.014 | 1.03 | **-24.5%** / -26.0% | -2.62 | +0.017R (26.5%) | F |
| v2 (parent) | 669 (278) | 78 | 59.5 | +0.293 / +0.260 | 2.21 | **-20.9%** / -26.8% | -2.05 | +0.270R (83%) | C (drawdown 36.2%) |

- **Both finalists fail.** Neither beats a random other coin bought on the same day.
- **v2's pooled +0.29R is a few crash days.** Its average entry day loses (t -2.05). The pooled figure comes from days when
  many coins crashed at once (2024 H2: +0.85R; 2025: +0.02R; 2026: -0.04R). The demo account, capped at 5% open risk,
  takes 131 of 669 trades. On a crash day it can take only a few of the many signals, and it takes every lonely losing
  one, so it loses 20.9% over the holdout (2025 -8.7%, 2026 -17.2%).

**App batch, All Binance perps, clean filter (the grade that counts):**

| Version | Out-of-sample trades | Win % | Avg R | PF | Demo return / DD | Grade | Main reasons |
|---|---|---|---|---|---|---|---|
| F1 | 135 | 66.7 | +0.071 | 1.34 | +1.7% / -5.4% | D | expectancy under 0.15R, OOS/IS 0.34, carried by a few coins |
| F2 | 255 | 40.8 | +0.026 | 1.11 | +3.4% / -6.3% | F | verdict reject, PF 1.11, carried by a few coins |
| v2 (parent) | 297 | 45.5 | +0.014 | 1.03 | +5.8% / -6.7% | F | verdict reject, drawdown 39.8%, carried by a few coins |

Reports: `vault/40-Backtests/2026-12-04 Crypto Crash Rebound v3 (round 6 F1|F2) BINANCE All Binance perps swing.md` and
`2026-12-04 Crypto Crash Rebound v2 BINANCE All Binance perps swing.md`. **Rebound verdict: no finalist may go live.**
v2's app grade stays C because the grade takes a strategy's best result, which is its today's-top-40 batch. On the
coins the live scan trades it grades F.

### ICT search (Sonnet, about 57,800 versions): no finalist
Code `scripts/research/crypto_round6/ict/`, log `data/results/research/crypto_round6/ict/`. Its signals matched the app's
`build_signals` bar for bar on BTC and ETH, and on 60 checks of a 499-bar window. Bar sanity (71 perps, 1h): 1 flat bar,
no zero opens or prices. The loader drops untraded bars, which leaves 48 gaps (47 in 2022).

- **Parents lose on both design periods.** Mean R at 1x costs, BTC/ETH/SOL training then validation: v2 -0.103 / -0.136,
  v3 -0.151 / -0.217, v4 -0.171 / -0.243, v5 -0.019 / -0.329. They lose on the top-10 coins too.
- **Searched:** 1h and 4h, BTC/ETH/SOL and the point-in-time top 10, long and short. Sweep source, CISD length, POI type,
  kill zones, discount and retrace, own trend, BTC regime, taker flow, volatility filters, stops, 1.5-4R targets, time stops,
  and 8 exit plans. 137 versions reached validation, in four waves.
- **None passed.** The closest were BTC/ETH/SOL 4h longs in a strong-BTC regime: +0.27R to +0.36R on validation, which
  `evaluate` grades A. But random entries under the same filter and exits made +0.20R to +0.31R (any-day percentile
  60-81%). They lost in Aug-Dec 2022, and the same entries on the top-10 coins made about 0R. The regime made the money,
  not the ICT trigger.
- **Shorts** made money only in bear months (the best: +0.099R, t 1.30, +0.014R at 2x costs).
- **Managed exits** raised the win rate but did not beat the plain exits on validation.
- **Not tested:** the `trail` and `take_early` plans. Reference files (not finalists):
  `data/results/research/crypto_round6/ict/closest/`.

### Trend search (Opus, about 47,500 versions): no finalist
Code `scripts/research/crypto_round6/trend/`, log `data/results/research/crypto_round6/trend/`. Its rebuilt top-40 lists
matched the shared cache in all 82 months. Its v1 and v3 figures matched round 2 exactly (v3: 2019 -0.21R, 2020 +2.37R,
2021 +0.47R), and its fast sequencing matched full engine runs on 4 versions (R differences under 3e-14). Bar sanity:
flat bars at most 0.021% a year, no zero opens or prices. DefiLlama stablecoin supply was readable (daily from 2017-11-29),
with tiny early values (about $110k), probably thin early coverage.

- **The breakout does not beat a random day, even in training.** v3 on training: any-day 63.5%, same-day 81%. The
  2020-21 profit is the regime, not the entry.
- **Long breakouts and squeezes** (16,559 versions): the best training versions (+0.9 to +1.2R) fell to -0.13 to +0.19R
  on validation; none reached t 2.5 (best 2.23). **Long pullbacks** (11,390): median -0.16R on validation. **MA
  crosses** (4,950): best t 1.12.
- **The new filters** (crypto breadth, alt basket against BTC, stablecoin supply) showed up among the best training
  versions but produced no validation survivor.
- **Short breakdowns** (8,169): 0 of 30 positive on validation. **Managed exits** lost their training gain on validation.
- **Three shorts survived every check but one.** They fade a bounce in lagging coins while BTC is under its 50-day average
  (24-49 validation trades, +0.49R to +0.84R). All three turn negative when that average moves to 70 or 100 days (2023:
  -0.48R to -0.56R), and two need exactly a 30-day lookback. They were weak in training (+0.09 to +0.15R), so they were
  not frozen.
- **Nearest long** (55-day high breakout among the top-10 90-day performers): 32 validation trades, +2.19R, demo +60.8%,
  but t 2.08, and it is negative without Oct-Dec 2023. That is one quarter of an alt rally.

## Verdict (2026-12-04)
**No crypto strategy was improved.** About 351,000 versions across the three families (rebound 246,000, ICT 57,800,
trend 47,500). Two finalists reached the holdout; both failed it and graded D and F in the app. No strategy file was
changed. The new data (breadth, alt basket against BTC, stablecoin supply) did not help.

What the round adds to the earlier ones:
- **Crash Rebound v2, the only crypto strategy the bot trades, grades F on the coins it trades** (All Binance perps:
  +0.014R, PF 1.03, drawdown 39.8%). On the point-in-time top 250 it lost 20.9% on the demo account over 2024-07 to
  2026-11. Its C comes from today's top 40 only. The bot takes it on ranks 1-100 (its `coin_ranks`), which this round did
  not test on its own.
- **On the coin sizes the bot trades,** measured after the verdict from the cached holdout trades (v2 is the parent, so
  nothing was chosen): point-in-time top 100: 236 trades on 36 entry days, +0.262R, PF 2.09. The pooled grade is A, but
  the demo account lost 5.1%, the result is -0.103R without the best 3 months, and the average entry day loses (t -1.72).
  By year: 2024 H2 +0.77R, 2025 -0.02R, 2026 +0.01R. Top 40: 94 trades on 22 days, +0.28R, C, demo +2.3%, -0.158R
  without the best 3 months, 2025 -0.13R. Since 2025 the strategy is flat; its average comes from the August 2024 crash.
- **Neither the trend breakout nor the ICT trigger beats random entries in the same market regime.** The regime (BTC
  strong, alts rising) made the money in 2020-21 and in 2023.
- **Shorts held only in bear months**, as in rounds 2 and 4.

Do not re-run these searches on 2017-2026 data. A new test needs data from 2026-12 on, or a new source.
