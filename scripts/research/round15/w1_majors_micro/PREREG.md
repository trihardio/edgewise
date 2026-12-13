# Round 15 W1: BTC/ETH perp low-timeframe rules from open interest and taker flow (prereg, 2026-12-13)

Written before any forward return of any rule below was computed. Seen so far: data sanity (`out/sanity.json`), the
walker reconciliation (`out/reconcile.json`) and outcome-blind event COUNTS on design data (`counts.py`,
`out/design_counts.csv`, features at decision time only; no return computed). Thresholds below were placed from those
counts (enough events per coin and side, in the tail of each distribution).

## Evidence that shaped the design (web search 2026-12-13; it shapes the prereg, not the result)
- Seven BTC liquidation cascades 2022-2025 on minute price and 5-minute leverage/flow data: no early-warning variable
  works across events; two types, endogenous build-ups and exogenous news shocks (Garcia Seuma, arXiv 2607.27070,
  2026). So: do not predict cascades, react after the forced selling is visible in open interest; expect the news
  type to keep going (one reason for the stop).
- In the same author's study of those cascades (arXiv 2608.03616, 2026) 88% of post-onset forced selling landed
  within thirty minutes and the cascades ran subcritical: forced flow is short and bounded, so F1 measures OI over
  30 minutes and trades after it. Fills in a cascade are worse (the 2x cost run is the stress).
- Overreaction after large NEGATIVE hourly Bitcoin shocks (Miralles-Quiros and Miralles-Quiros, "Intraday Bitcoin
  price shocks: when bad news is good news", Journal of Applied Economics 25(1), 2022, 1294-1313), stronger for
  larger shocks; reversion of falls stronger than of rises ("Asymmetric Mean Reversion of Bitcoin Price Returns",
  Sheffield Hallam): the long rebound side is the stronger prior, the squeeze-fade short the weaker one.
- Order-flow imbalance predicts at seconds to minutes (Cont et al. framework; arXiv 2602.00776, Binance futures 1 s,
  2022-2025) but smoothed taker flow traded on BTCUSDT minute bars lost after costs (a non-peer-reviewed working paper,
  vankyle00.github.io trading-models III). F2
  (taker absorption at 60 minutes) has a weak prior.
- Some exchanges misquote perp open interest (Giagkiozis and Said, Ledger 2024); the Binance archive here has its own
  faults (sanity below). K33 (via The Block 2025): after liquidation peaks BTC's 30-day median return is negative, a
  multi-week effect, a reason to keep holds short.
- Ledger parents: A06/A28 price-only flush rebound (A28 design +0.274R, holdout -0.224R); A07 price-only 15m-4h
  breakouts (in-sample -0.03 to -0.13R); B18 Bybit-OI liquidation-map flush (next 4h up in 9 of 9 cells but +0.02 to
  +0.13% net, 180 days, one regime). New here: open interest at 5-minute resolution as the forced-close/new-position
  filter, minute bars, BTC/ETH perps with their own funding, 2020-2026.

## Data
- `data/cache/round13_crypto/perp_1m/{BTC,ETH}USDT.parquet` (2020-01-01..2026-12-10; no missing minutes; 387/677
  flat bars; zero-volume bars dropped as in round 13).
- Open interest: BTC `data/cache/binance_vision/hourly/metrics_BTCUSDT.parquet` (2020-09-01..2026-10-31) plus this
  folder's fetch 2026-11-01..12-10; ETH fetched here, archive starts 2021-12-01 (earlier days 404). So ETH OI rules
  have only 2022 in design.
- Metrics timing (sanity.json): the change between rows T-5 and T matches the price move over [T-5, T] (abs corr
  0.20 BTC / 0.46 ETH vs 0.10 / 0.20 for the next block): a row is the OI AT its stamp. Used conservatively: a
  decision at D reads rows stamped <= D-5.
- Archive faults: BTC 2021-05-22 05:15-05:35 (OI 27k -> 2.8k -> back), ETH 2026-10-15 10:55-12:50 (two series
  interleaved). Causal mask: a 5-minute OI change > 10% while price moved < 2% marks a fault row; a decision is
  OI-invalid when a fault row lies in the 3 hours of rows it can see. OI z-scores use a robust scale (1.4826 x the
  median |change| of the prior 30 days) so faults do not inflate it.
- Funding: shared funding files + round 13's extension, every settlement crossed. Regime: shared label
  (`round14/regimes_crypto.csv`) and fast bear (BTC 30-day return < -15%), both of the previous UTC day.

## Features (decision grid every 5 minutes; bars stamped < D; OI rows stamped <= D-5)
`atr` = mean 1h true range over 24 completed hours / close. `retW` = close move over W minutes. `zoiW` = (OI change
over W minutes) / robust 30-day scale. `shW` = taker-buy quote / quote volume over W minutes; `zshW` = its z against
the prior 30 days of the same grid. `rng_hi/lo` = 6h high/low of bars D-365..D-6; a fresh break = the last close
beyond it and the close 5 minutes earlier not.

## Families (mechanism) and round 1 versions (20)
Common exit X1: stop S = max(0.75 x atr, 0.30%) from the fill, target 2R, time exit `hold`. Entries: E1 market at the
open of D+1 (1 bar latency); E2 limit (maker 0.02%, fills only if a bar trades through by 1 tick, unfilled = 0R);
E3 stop entry (taker). A fire mutes the same rule on the same coin for 60 minutes; one position or pending order per
coin and version.
- **F1 OI flush** (forced closes: OI falls fast while price is pushed; forced flow is price-insensitive, impact
  should partly revert once it stops). Long: zoi30 <= -4 and ret30 <= -1.5 atr. Short (squeeze fade): zoi30 <= -4 and
  ret30 >= +1.5 atr. hold 240. Entries E1; E2 limit at close -/+ 0.25 atr, 30 min; E3 stop at close +/- 0.25 atr
  (rebound under way), 60 min. V01 L-E1, V02 L-E2, V03 L-E3, V04 S-E1, V05 S-E2, V06 S-E3.
- **F2 taker absorption** (aggressive sellers meet passive buyers who absorb without letting price fall; when the
  aggressors stop, price moves the other way). Long: zsh60 <= -2 and ret60 >= 0. Short: zsh60 >= 2 and ret60 <= 0.
  hold 240. Entries as F1. V07 L-E1, V08 L-E2, V09 L-E3, V10 S-E1, V11 S-E2, V12 S-E3.
- **F3c OI-confirmed break** (new positions opening with aggressive flow in the break direction = fresh conviction,
  continuation). Long: fresh 6h high break, zoi60 >= 2, zsh30 >= 1. Short: fresh 6h low break, zoi60 >= 2,
  zsh30 <= -1. hold 480. E1; E2 limit at the broken range edge (retest), 120 min. V13 L-E1, V14 L-E2, V15 S-E1,
  V16 S-E2.
- **F3f covering break, faded** (a break made by closing positions, OI falling, has no new money behind it).
  Short: fresh 6h high break with zoi60 <= -2. Long: fresh 6h low break with zoi60 <= -2. hold 240. E1; E2 limit at
  close +/- 0.25 atr, 30 min. V17 L-E1, V18 L-E2, V19 S-E1, V20 S-E2.
- **F4 volatility gate** (round 2): only when atr >= 0.42% (an average hour moves at least 3 x the 0.14% round trip).

## Round 2 (design only; V21..V40 at most)
Candidates: up to 4 round-1 versions with >= 30 filled design trades and design mean R > 0 at 1x, best mean R first
(if none qualifies, the 2 best by design mean R get steps a and b only, to measure the gate and the exit, then stop).
Each candidate gets single steps: (a) F4 gate; (b) X2 managed exit: break-even (entry + round-trip cost) from the bar
after +1R is touched, target 3R, same hold; (c) regime gate: keep the shared labels whose design mean R > 0 on >= 10
trades (chosen on design); (d) one threshold step stricter (F1 z 5, F2 z 2.5, F3 z 2.5). Then at most 4 combinations
for the top 2 candidates, combining the steps that raised BOTH design mean R and design bootstrap 5th percentile.

## Splits, cells and statistics
Design = signals before 2023-01-01; validation = 2023-01-01..2026-12-10, whole and per calendar year. The validation
years were read by earlier rounds for other rules; no clean holdout exists; the paper forward test is the held-back
test. Every version: design numbers at 1x and 2x costs, by shared label, fast bear and year. Validation is read once
per finalist only (round 3), never for the other versions. Mean R is per signal (unfilled limit/stop = 0R); trades =
filled. Win rate and break-even win rate on filled trades.

## Controls (both, 200 draws, one substitute per real signal, same side/entry/stop formula/exits, 1x costs)
(a) random decision minute in the same coin, split, UTC hour and shared regime; (b) the signal shifted by a random
1-7 days. Beats = real mean R above the 95th percentile of the 200 draw means (round 14 precedent).

## Pass rule (brief D-188, made exact; stricter where stated)
Design: >= 30 filled trades or >= 20 signal days; mean R > 0; day-clustered bootstrap (2,000) 5th pct > 0; PF >= 1.2;
mean R > 0 at 2x; beats control (a) and (b).
Validation: >= 30 trades or >= 20 days; mean R > 0; mean R > 0 at 2x; PF >= 1.1; mean R > 0 on the worse coin alone
(the "without best 3 coins" test with two coins) and without the best 10 days; beats control (a); mean R > 0 in at
least 3 of the validation years it traded (2026 counts with >= 10 trades).
Finalists: at most 3 that pass design, ranked by design bootstrap 5th pct, at most 2 per family. If none passes design,
the best 1 by design bootstrap 5th pct gets one validation read FOR INFORMATION, labelled failed, never paper.
A finalist that passes both goes to the paper route at 0.25% (config/risk.yaml paper_route); backtest_gates reported
beside it, never claimed unless met.

## Monte Carlo and demo (finalists)
Day-clustered bootstrap, 5,000 draws, design and validation separately: 5/50/95th pct of mean R, total R, max
drawdown at 0.25% and 1%, P(-5R before +5R). Demo: 100,000 USDT, 0.25% and 1% of equity a trade, risk.yaml account
limits (5% open risk, 3% daily loss stop, 15% drawdown halt reported), one position per coin, 1x and 2x costs, plus
the 5th-percentile max drawdown over 500 random orders of same-day exits.

## Causality
For 3 signals per family, recompute the features from data truncated at the decision minute and compare.

## Budget
Round 1: 20 versions. Round 2: at most 20. Total at most 40.
