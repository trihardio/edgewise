# Round 15 W1: BTC/ETH microstructure, low timeframe (saved by the lead from the agent's hand-back, 2026-12-13)

The agent's harness blocked `report.md`; this is its hand-back text. Full tables: `out/tables.md`, `out/val_table.md`.

## Verdict
No rule passes; nothing goes to paper. 30 versions (round 1: 20 versions, 19 negative on design; round 2 design-only:
10, of which V23, V27, V30 passed design, all F3c long; round 3: one validation read each for V30 and V23 plus the
no-gate twins V27 and V13; all four fail). Earlier rounds read the validation years for other rules; no clean holdout.

## Setup
- Data: `round13_crypto/perp_1m` BTC and ETH 2020-01..2026-12-10; BTC 5-minute open interest from 2020-09 (extended to
  12-10 here); ETH 5-minute open interest fetched here (`fetch_metrics.py`, 528,628 rows; archive starts 2021-12-01);
  real funding.
- Costs: taker 0.05%, maker 0.02% (fills only when the bar trades through the limit by one tick; unfilled = 0R), 2 bps
  slippage; every run also at 2x.
- Timing: one bar of latency. Each OI row is read one 5-minute period after its stamp (timing test: the row is the
  value at its stamp; correlation 0.20 BTC / 0.46 ETH with the same 5 minutes vs 0.10 / 0.20 the next).
- Simulator `lib.walk` (from round 13): matches round 13 on 400 plans (max gap 2e-16R) and the official engine on 423
  trades (max gap 2e-12R); limit and stop-entry paths pass hand-made bar checks.
- Causality: 12 signals recomputed on data cut at the decision minute; all features match, all 12 fire.
- Prereg `PREREG.md` (sha256 bc5fe4fa...aca5). `DEVIATIONS.md`: controls only for versions passing every other check;
  float32 for non-price features; data loaded one split at a time; an extra round 2 "wide stop" step on 5 market
  versions (refines losers: treat as risk F6/F7).

## Evidence that shaped the prereg (not the result)
arXiv 2607.27070 (no early warning of cascades works consistently); arXiv 2608.03616 (88% of forced selling within 30
minutes: set the 30-minute window); Miralles-Quiros, Journal of Applied Economics 2022 (bitcoin overreacts after negative
shocks); arXiv 2602.00776 and 2108.09750 (order-flow effects last seconds to minutes); a non-peer-reviewed working paper
(minute taker flow loses after costs); Giagkiozis and Said, Ledger 2024 (some exchanges misquote OI); K33 via The Block
2025 (weak 30-day returns after liquidation spikes).

## Every version, design 2020-01..2022-12
Win = win rate / break-even win rate; regime columns mean R. Full columns in `out/tables.md`.

|ID|Version|Trades|Fill|Win / BE|R 1x|R 2x|PF|Boot5|Bull|Mixed|Bear|
|---|---|---|---|---|---|---|---|---|---|---|---|
|V01|F1 long mkt|277|1.00|.33/.43|-0.273|-0.492|0.65|-0.410|-0.21|+0.06|-0.32|
|V02|F1 long lim|210|0.76|.33/.41|-0.156|-0.264|0.73|-0.270|-0.25|-0.29|-0.12|
|V03|F1 long stop|225|0.82|.36/.45|-0.185|-0.372|0.69|-0.307|-0.02|-0.18|-0.24|
|V04|F1 short mkt|218|1.00|.31/.42|-0.294|-0.498|0.62|-0.444|-0.27|-0.58|-0.27|
|V05|F1 short lim|163|0.75|.28/.41|-0.255|-0.357|0.56|-0.383|-0.30|-0.47|-0.21|
|V06|F1 short stop|168|0.77|.33/.43|-0.214|-0.398|0.64|-0.346|-0.24|-0.02|-0.23|
|V07|F2 long mkt|179|1.00|.32/.53|-0.410|-0.658|0.42|-0.548|-0.54|-0.24|-0.29|
|V08|F2 long lim|95|0.52|.43/.48|-0.054|-0.137|0.81|-0.151|-0.04|-0.13|-0.05|
|V09|F2 long stop|95|0.52|.33/.53|-0.205|-0.325|0.44|-0.303|-0.19|-0.16|-0.23|
|V10|F2 short mkt|195|1.00|.41/.48|-0.172|-0.387|0.72|-0.320|-0.34|+0.24|-0.07|
|V11|F2 short lim|93|0.47|.41/.49|-0.080|-0.153|0.73|-0.186|-0.09|+0.27|-0.23|
|V12|F2 short stop|121|0.60|.38/.41|-0.051|-0.211|0.86|-0.184|-0.16|+0.15|+0.05|
|V13|F3c long mkt|330|1.00|.43/.40|+0.079|-0.134|1.12|-0.060|-0.17|+0.09|+0.21|
|V14|F3c long lim (range retest)|242|0.75|.38/.39|-0.023|-0.113|0.95|-0.134|-0.05|-0.32|+0.03|
|V15|F3c short mkt|269|1.00|.35/.39|-0.110|-0.304|0.85|-0.249|-0.23|-0.17|-0.03|
|V16|F3c short lim|218|0.82|.34/.38|-0.094|-0.188|0.84|-0.220|-0.13|-0.16|-0.06|
|V17|F3f long mkt|312|1.00|.40/.47|-0.161|-0.341|0.76|-0.287|-0.01|+0.68|-0.26|
|V18|F3f long lim|197|0.63|.36/.43|-0.110|-0.187|0.75|-0.217|-0.10|+0.20|-0.13|
|V19|F3f short mkt|228|1.00|.43/.48|-0.125|-0.303|0.80|-0.267|-0.07|-0.01|-0.17|
|V20|F3f short lim|141|0.62|.38/.42|-0.061|-0.137|0.85|-0.169|-0.11|+0.09|-0.06|
|V21|V13 + volatility gate|317|1.00|.42/.40|+0.055|-0.141|1.08|-0.081|-0.20|+0.09|+0.19|
|V22|V13 + break-even, 3R target|320|1.00|.24/.22|+0.052|-0.151|1.10|-0.086|-0.30|+0.34|+0.21|
|V23|V13 bear+mixed only|224|1.00|.46/.39|+0.198|+0.016|1.33|+0.027|-|+0.09|+0.21|
|V24|V13 z 2.5|215|1.00|.40/.40|-0.021|-0.238|0.97|-0.188|-0.13|+0.03|+0.02|
|V25|V04 wide stop|218|1.00|.39/.46|-0.111|-0.217|0.76|-0.228|-0.26|-0.17|-0.05|
|V26|V10 wide stop|192|1.00|.45/.53|-0.096|-0.210|0.73|-0.195|-0.21|+0.32|-0.09|
|V27|V13 wide stop|304|1.00|.47/.41|+0.126|+0.031|1.28|+0.007|-0.08|+0.03|+0.25|
|V28|V17 wide stop|304|1.00|.49/.55|-0.098|-0.186|0.77|-0.192|-0.03|+0.21|-0.14|
|V29|V19 wide stop|226|1.00|.48/.54|-0.072|-0.159|0.81|-0.169|-0.06|-0.07|-0.08|
|V30|V13 bear+mixed + wide stop|204|1.00|.50/.40|+0.225|+0.131|1.55|+0.069|-|+0.03|+0.25|

Design controls (200 draws, mean / 95th pct): V23 (a) -0.193/-0.035, (b) -0.242/-0.111; V27 (a) -0.088/+0.016,
(b) -0.132/-0.047; V30 (a) -0.093/+0.011, (b) -0.177/-0.074. All three beat both. Gross move 4h after the signal:
F1 long BTC +0.22% / ETH -0.39%; F2 long about 0; F3c long +0.24% / +0.27%; F3f long +0.38% / +0.09%; any 5-minute
decision +0.02% / +0.05%.

## Validation (one read each; `out/val_table.md`)
- V30: 328 trades, -0.007R, 2x -0.159R, PF 0.99, bootstrap 5th pct -0.121; BTC +0.030R, ETH -0.050R; without the best
  10 days -0.143R; bear +0.007R (220), mixed -0.035R (108), fast-bear +0.033R (67); controls (a) -0.123/-0.046,
  (b) -0.138/-0.056; years 2023 +0.108R, 2024 -0.212R, 2025 +0.012R, 2026 +0.008R. Meets the trade count, beats
  control (a), positive in 3 of 4 years; fails mean R, 2x costs, PF, worse coin and without-best-10-days.
- V23: 367 trades, -0.026R, 2x -0.306R, PF 0.96; 2023 +0.281R, 2024 -0.153R, 2025 -0.148R, 2026 -0.032R. Fails.
- V27 (V30 without the gate) -0.032R on 781 trades; V13 -0.092R on 850 trades.
- Costs against gross per trade (V30): design gross +0.294R (0.444% of price), fees 0.067R, net +0.225R; validation
  gross +0.091R (0.055%), fees 0.095R, funding 0.003R, net -0.007R. The stop shrank from 1.84% to 1.26% as
  volatility fell, so the fixed cost became a bigger share of R. The signal is real (beats random) but smaller than
  the costs: ledger cause F4. 169 of 204 design trades were in 2022 (F1, F7).

## Monte Carlo (5,000 day-clustered draws), V30
| Split | Mean R 5/50/95 | Total R 5/50/95 | Max DD at 1% 5/50/95 | P(-5R before +5R) |
|---|---|---|---|---|
| Design | +0.069 / +0.225 / +0.377 | 13.6 / 45.8 / 78.9 | -16.9 / -9.6 / -5.8% | 0.19 |
| Validation | -0.123 / -0.007 / +0.110 | -39.5 / -2.1 / 36.1 | -40.0 / -23.3 / -12.4% | 0.52 |

## Demo account (100,000 USDT, risk.yaml limits), V30
| Split | Costs | Risk | Total | Max DD | Trades/yr |
|---|---|---|---|---|---|
| Design | 1x | 0.25% | +12.0% | -1.9% | 130 |
| Design | 1x | 1% | +55.6% | -7.5% | 130 |
| Design | 2x | 1% | +28.4% | -8.7% | 130 |
| Validation | 1x | 0.25% | -0.7% | -3.8% | 84 |
| Validation | 1x | 1% | -4.8% | -14.4% | 84 |
| Validation | 2x | 0.25% | -12.4% | -12.5% | 84 |
| Validation | 2x | 1% | -41.5% | -41.7% | 84 |

At 2x and 1% the 15% drawdown halt hits on 2024-08-24. No trade needs more than 3x leverage. Same-day exit order
changes nothing. V23 validation 1x: -2.6% at 0.25%; -13.4% at 1% (DD -28.3%, halt 2025-04-10). Backtest gates for
V30: only the 100-trade minimum is met.

## Finalist rule V30 (exact; paper route NO, failed validation)
BTCUSDT.P and ETHUSDT.P, decide every 5 minutes at minute D on bars closed before D. Regime: the previous UTC day's
shared label is bear or mixed. Break: close(D-1) > the 6-hour high of 1m bars D-365..D-6 and close(D-6) <= it. OI:
zoi60 = (OI[D-5]/OI[D-65] - 1) / (1.4826 x median absolute 60-minute change over the prior 30 days) >= 2, no fault row
in the last 3 h (5-minute change over 10% with price move under 2%). Taker: zsh30 = (30-minute taker-buy share - its
30-day mean) / its 30-day std >= 1. Buy at the open of D+1; stop entry x (1 - max(1.5 x ATR1h, 0.6%)), ATR1h = mean of
24 completed 1h true ranges / close; target 2R; time exit 480 minutes; one position per coin; a signal mutes the coin
for 60 minutes. Code: `fam.py` (mask F3c, plan), `lib.py` (features, walk). The DSL has `taker(n)` and `zscore`, no OI.

## Not tested
Premium index (no family used it); liquidation history (not free for USDT perps); Bybit OI for ETH 2020-21;
second-level order flow (effects are seconds against a 0.14% round trip); partial and trailing exits (only break-even,
V22); stop entries for F3 (the break is the trigger); validation for non-finalists (never read, as preregistered).

## Data faults and bugs
OI faults BTC 2021-05-22 05:15-05:35 and ETH 2026-10-15 10:55-12:50 (masked); ETH OI archive starts 2021-12-01 (404
before); missing 5-minute rows BTC 478 in 2021, 432 in 2024. Harness bugs, all fixed and recomputed: round 2 combination
dropped the stop width; demo booked an exit before its entry when the stop hit in the fill minute; same-day shuffle
same flaw; causality OI grid ended one row early (touches only the last cached row, no trade); a 570 s numpy date lookup
replaced. `data/raw_metrics/` (1,876 zips, 23 MB) is not git-ignored.
