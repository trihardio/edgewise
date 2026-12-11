# Crypto round 12: pre-registration (written 2026-12-10 UTC morning, before any test window below was read)

Owner: workstream W3 of the 2026-12-10 overnight team. Rassam's ask (2026-12-10): "improve all of the models ... make
all of them profitable with high win rate ... look at all positions, all profits and losses ... huge changes from
previous models". "Profitable with high win rate" is a target; the result is what the data says.

Read before writing this file (so it is NOT fresh for me): the paper ledger `data/portfolio/paper.json` as it stood on
2026-12-09 21:45 UTC (264 closed crypto trades, 269 unfilled orders), and the round 6, 7, 10, 11 notes and the ledger.
The paper ledger is therefore the hypothesis source of this round, never its test set.

## Families, versions and looks (frozen)

| Family | Versions | Design / training | Validation | Holdout (one look) | Window status, declared |
|---|---|---|---|---|---|
| F0 Paper forensics, reconciliation, ICT comparison | descriptive, no gate | paper ledger 2026-11-28 to 2026-12-09 | - | - | fresh bars, read now |
| F1 Meta-label on the bot's intraday level-limit plans | M1 logistic, main effects, one model per side; M2 = M1 plus regime interactions (BTC above/below 200d and 50 EMA, breadth) | plans made 2020-01-01 to 2022-12-31 | 2023-01-01 to 2024-06-30 | 2024-07-01 to 2026-11-27 | Read by D-157 (plain plans by year), D-161 and round 10 (partial). Never read for a meta rule. A pass earns a paper forward test, not a claim. |
| F2 Cross-sectional learned ranker, weekly, Binance USDT-M perps, PIT top 100 | X1 market neutral (long top 10, short bottom 10); X2 regime-conditional two-sided (long-only top 10 when BTC > 200d and breadth > 50%, short-only bottom 10 when BTC < 200d and breadth < 50%, else X1) | walk-forward: expanding ridge fit, first fit on 2020-02 to 2021-12, refit every 13 weeks with a 1-week gap; design read = 2022-01-03 to 2024-06-24 rebalances | - | 2024-07-01 to 2026-10-31 | Read by round 11 for funding tilt, positioning, dilution only; unread for these rules |
| F3 Delisting notice short on Bybit and OKX notices | V1 = the frozen D-173 rule (entry first 1h open >= 5 min after the notice, stop 2 x ATR24, no target, 72 h), applied to (a) the Binance perp of the same coin, (b) the venue's own perp | none (rule frozen on Binance notices) | - | every Bybit / OKX delisting notice the public APIs return, one look | New event source for a frozen rule |

Total looks this round: at most 1 (F1, the version validation picks) + 2 (F2) + 1 (F3, two legs reported, leg (a)
judged) = 4. With 4 looks the t bar below is 2.5 (about a 5% family-wise level for 4 one-sided looks), not 2.0.

## F1 rules
- Plans: D-157's stored intraday plans (`limits.for_coin` on closed 1h spot bars, every 24th hour per coin, PIT top
  250 members) with round 10's chart flags from the live `hunt.confirmations`; outcome = the bot's protect exit at 1x
  costs (`prot_r1`), unfilled = 0R; 2x costs = `prot_r2`.
- Features, all known at the plan's decision time: level type (fair value gap, order block, support/resistance), the
  six chart flags and their count, stop distance in ATRs, limit distance from the close in ATRs, ATR as % of price,
  the plan's cost in R, perp yes/no, hour of day (sin, cos), BTC above 200d and above 50 EMA and breadth of the PIT
  top 100 above their 50 EMA (all from the previous daily close, round 10's `regime_daily`), coin return over the last
  24 h and 168 h, BTC return over the last 24 h and 168 h, log of the coin's 24 h quote volume.
- Label: filled and `prot_r1 > 0`. Model output: P(win | fill). Plans ranked by predicted P within each side.
- Choice on validation only: M1 or M2, and a cut at the top 5%, 10% or 20% of training-set scores, the one with the
  best R a fill on validation with at least 1,000 validation fills. Stop with no holdout look if the best has R a
  fill below +0.05 on validation or below the same-count random pick of the same days.
- Holdout pass rule (all): R a fill >= +0.15 at 1x and > 0 at 2x costs; PF >= 1.3; >= 100 fills; day-clustered
  t >= 2.5; beats a random pick of the same number of plans from the same days and side (p < 0.05, 1,000 draws);
  positive in each of 2024-H2, 2025, 2026; holdout / validation R >= 0.5; demo 1% risk at the bot's 3x cap, max
  drawdown <= 25% and Monte Carlo 95th-percentile drawdown <= 35%. Win rate reported beside its break-even and fills
  a year.

## F2 rules
- Universe each Monday 00:00 UTC: PIT top 100 Binance USDT-M perps by prior 30-day quote volume, at least 60 days of
  bars, no index perps. Round 11's panel (`data/cache/round11_baskets/panel_full.parquet`) and round 10's simulator
  with round 11's liquidation rule (a 1x isolated short closed at +100%), real funding, fee and slippage as round 10
  (k = 1 and k = 2).
- Features (cross-sectional ranks in [-0.5, 0.5] each Monday): return 7 d, 28 d skipping the last day, 84 d skipping
  7 d; realized volatility 28 d; max daily return 28 d; 7-day mean funding; volume 7 d over volume 28 d; log listing
  age; beta to BTC 90 d; residual return 28 d against BTC; distance from the 90 d high; Amihud illiquidity 28 d.
- Target: the coin's next-week return net of the funding a long pays, minus the cross-sectional median, ranked.
- Model: ridge regression (lambda fixed at 1.0 on the ranked features, no search), fit on all prior Mondays with a
  one-week gap, refit every 13 weeks.
- Design pass (needed before the holdout look): walk-forward Sharpe >= 1.0 at 1x and >= 0.5 at 2x; >= 0.5 without its
  10 best coins; no calendar year below -10%.
- Holdout pass rule (all): Sharpe >= 1.0 at 1x and >= 0.5 at 2x; >= 0.5 without its 10 best coins; weekly t >= 2.5;
  max drawdown <= 25%; both 2024-H2 + 2025 and 2026 positive; holdout Sharpe / design Sharpe >= 0.5.

## F3 rules
- Notices: Bybit `GET /v5/announcements/index` (type delistings) and OKX `GET /api/v5/support/announcements`
  (delisting type), public, no key. A site that refuses a script gets no disguised retry.
- Coins with a Binance delisting or Monitoring Tag notice within 7 days either side are reported apart (not
  independent of the Binance sample).
- Pass rule (leg a, independent events): >= 30 trades on >= 20 days; average R >= +0.15 at 1x, > 0 at 2x; PF >= 1.3;
  day-clustered t >= 2.5; > 0 without the best 5 days.

## Not tested this round, declared now
- Meta-labeling of other strategies' signals: no live crypto strategy has more than a few hundred design trades except
  the retired ICT and the limit plans; ICT's own signal is negative before any filter (rounds 1, 3, 6), so a meta
  model on it would select from a losing pool. Recorded, not run.
- Anything on 5-minute bars, memecoin or DEX data, market-cap ranks (no free history).
