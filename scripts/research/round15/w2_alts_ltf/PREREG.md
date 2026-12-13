# Round 15 W2: altcoin perp low-timeframe long/short rules with cross-coin information (preregistration)

Written 2026-12-13 before any signal, return or trade was computed. Only data sanity (bar counts, gaps, schemas) and
the point-in-time list sizes were looked at. Rules follow `scripts/research/round15/BRIEF.md`; where this file is
stricter it says so. Deviations go to `DEVIATIONS.md` before the affected result is read.

## Data and universe
- Bars: Binance USDT-M perp 15m klines with taker-buy quote share (`taker`). The shared set
  (`data/cache/binance_vision/perp_15m`, 60 coins) was chosen by membership count before 2025, so it leans to
  survivors. This workstream fetches 15m klines (data.binance.vision monthly archive) for every point-in-time member
  month it lacks (`fetch15.py`, cached in `data/perp_15m/`). 1h bars: `data/cache/binance_vision/perp_1h` (657 perps).
- Universe at a bar t: perps in `perp_members_100.json[month(t)]` (top 100 USDT-M perps by quote volume over the 30
  days before the month start, known at 00:00 UTC of the month's first day), minus BTCUSDT and ETHUSDT (majors, not
  alts), minus `crypto_universe.not_a_coin` (1000/1000000/1M prefixes stripped), and the coin's bar t must have traded
  (quote volume > 0). Binance only: Bybit perps are not in the archive set (named as a gap in the report).
- Splits (fixed by the lead): design = signal bars from 2020-10-01 to before 2023-01-01; validation = 2023-01-01 to the
  last bar (2026-10-31), scored whole and per year 2023, 2024, 2025, 2026. These validation years were already read by
  earlier rounds for other rules; a pass earns a paper forward test, not a claim of edge.
- Regime at a decision time t: the label of the last closed UTC day before t's date. Shared label from
  `scripts/research/round14/regimes_crypto.csv` (bull/mixed/bear on BTC daily). Fast bear: BTC daily close more than
  15% below the close 30 days earlier (`src/edgewise/data/regime.py` definition, same CSV closes). BTC volatility
  state: realized std of BTC perp 1h log returns over the 24 closed hours before t; "high" when above the median of
  that series over the 90 days before t.

## Costs (fixed by the brief)
Alt legs: taker 0.05% a side + slippage 10 bps a side on every market, stop and target fill (engine convention).
Limit entries: maker 0.02%, no entry slippage, filled only if the bar trades through the limit by at least one tick
(tick proxy = the smallest positive step between distinct closes of that coin in that month); unfilled orders count
0R in the mean and the fill rate is reported. BTC hedge leg (F3): 0.05% + 2 bps a side. Funding: the real funding
series (`funding/`, else `funding_archive/`) for every stamp inside (entry, exit]; long pays a positive rate. Where no
series covers the trade, 0.01% per 8h at 00/08/16 UTC, counted and reported. 2x costs = fees and slippage doubled,
funding kept at its real value (so a funding credit is never doubled into a gain).

## Engine conventions (from `src/edgewise/backtest/engine.py`, reconciled in `reconcile.py`)
Signal on bar t's close, market fill at bar t+1's open with slippage. Stop and target fixed from the fill at the
signal-time distance (limit orders keep the signal's stop and target prices). Inside a bar the stop is checked first;
a gap through the stop fills at the open. Time exit after H full bars from the fill bar, at the next open.
R = (side x (exit fill - entry fill) - fees - funding) / |entry fill - stop|. One position per coin per version: a
signal in a coin with an open trade or a live order of the same version is skipped.

## Families, mechanisms and round 1 versions (16)

### F1 BTC-impulse lead-lag (15m). Parents: A46 (daily relative F1/F2, failed or unlooked) and A14 (1h "alts lagging
BTC catch-up", correlation -0.03 to -0.06, no edge after costs). New: 15m resolution, a k-sigma BTC impulse trigger and
a beta-gap trigger, so only bars where the expected catch-up is at least twice the round trip.
Mechanism: price discovery happens in BTC; smaller alts adjust with a delay (Kurihara and Matsumoto, BTC to altcoin
transmission at 1-minute data, strongest in small caps); a laggard after a large BTC bar should close part of its gap.
- zb = r_btc(t) / sd_btc(t): BTC 15m log return over the std of the previous 672 bars (7 days, bar t excluded).
- beta: OLS slope of the coin's hourly log returns on BTC's over the 720 hours that closed at or before bar t's open
  (>= 500 valid hours; clipped to [0.3, 3]).
- implied m = beta x r_btc(t); captured c = r_coin(t) / m; gap g = m - r_coin(t).
- Long when zb >= k and c <= 0.3 and g >= 0.6%; short when zb <= -k and c <= 0.3 and -g >= 0.6%.
- Stop distance |g| x close(t); target 2R; time exit H bars.
- V01 k=4, H=8, E1 market next open. V02 as V01 with E2 limit at close(t) -/+ 0.25 x stop distance, live 2 bars.
  V03 as V01 with E3 stop entry at high(t) (long) / low(t) (short), live 2 bars. V04 k=3, E1, H=8.
  V05 k=4, E1, H=4. V06 the same rule on 1h bars (1h impulse, sd over 168 hours, g >= 0.9%), E1, H=4 hours.

### F2 Idiosyncratic volume shock with taker flow (15m). Parents: A17/A18 (1h pump event study and Pump Fade: r24 >=
30% or r1 >= 10% pumps, price-led), A48-A50 (whale/OI pump rules on 1h/4h). New: 15m resolution, a volume shock (not
a price pump), a BTC-flat filter so the move is coin-specific, taker-flow direction, and intrabar failure for the fade.
Mechanism: an idiosyncratic burst of aggressive buying (selling) with BTC flat is informed or forced flow that
continues while the information spreads; if aggressive flow could not hold the price inside the bar (long wick
against the flow), the flow was absorbed and the move reverses (exhaustion).
- vz = (ln qv(t) - mean ln qv over previous 672 bars) / std (same window); z_coin = r_coin(t) / sd_coin(t) (672 bars).
- BTC flat: |zb(t)| <= 1 and |BTC log return over bars t-3..t| <= 2 sd_btc(t). Taker share tau(t); close location
  CL = (close - low) / (high - low).
- Continuation (F2c): long when vz >= 4, z_coin >= 3, tau >= 0.60, CL >= 0.7; short when vz >= 4, z_coin <= -3,
  tau <= 0.40, CL <= 0.3. Stop below the signal bar's low (long) / above its high (short): distance
  max(close - low, 0.6% x close) for longs, max(high - close, 0.6% x close) for shorts.
- Fade (F2f): short when vz >= 4, tau >= 0.60, (high/open - 1) >= 3 sd_coin and CL <= 0.3; long when vz >= 4,
  tau <= 0.40, (1 - low/open) >= 3 sd_coin and CL >= 0.7. Stop above the high (short) / below the low (long),
  distance max(high - close, 0.6% x close) / max(close - low, 0.6% x close).
- Target 2R, time exit H = 16 bars (4h).
- V07 F2c E1. V08 F2c E2 limit at the signal bar's midpoint, live 4 bars. V09 F2c E3 stop entry through high(t)
  (long) / low(t) (short), live 4 bars. V10 F2f E1. V11 F2f E2 limit at the midpoint, live 4 bars. V12 F2f E3 stop
  entry through low(t) (short) / high(t) (long), live 4 bars.

### F3 Intraday cross-sectional dispersion, beta-hedged (1h). Parents: A57-A59 (pairs, residual reversal, residual
momentum mirror, daily, failed), A63 (weekly baskets, failed). New: hourly decisions and holds of 6 h, a dispersion
state gate, and a funding-adjusted strength variant.
Mechanism: in high-dispersion hours coin-specific news and flows dominate; intraday momentum after abnormal moves
(Caporale and Plastun, hourly; Shen, Urquhart and Wang, intraday time-series momentum) says residual winners keep
winning over hours; crowded funding marks weak hands.
- Eligible at hour h: universe as above with 24 closed hourly bars. R4, R24: 4h and 24h log returns to h's close.
  Residual R24 = R24 - beta x R24_btc (beta as F1, hourly). D(h) = cross-sectional std of R4. Trade only when
  D(h) >= the 80th percentile of D over the previous 720 hours.
- Each trade: the coin leg at side s plus a BTC leg of -s x beta notional (beta-hedged). Exit after H = 6 hours (at the
  open of the 6th bar after the fill bar), or earlier at the next open after an hourly close where the hedged mark is
  below -2 x sd_res x sqrt(H) (sd_res = std of the coin's hourly residual returns over 720 hours), which is also the
  R unit.
- V13 F3m momentum: long the top 5, short the bottom 5 by residual R24; E1 market next open.
  V14 F3m with E2: coin-leg limit at close(h) -/+ 0.5 x sd_1h (the coin's hourly return std) live 1 bar; BTC hedge
  at the fill bar's close. V15 F3r reversal: long the bottom 5, short the top 5; E1. V16 F3f strength = z(residual
  R24) - z(last settled funding rate) across coins; long top 5, short bottom 5; E1.

## Round 2 (refine on design only; versions V17-V40, at most 24, total <= 40)
Chosen from round 1 design numbers only and written to `ROUND2.md` (with its sha256 in `ROUND2.sha256`) before any
round 2 number is computed. Allowed moves: the other time exit (F1 H 4/8 bars, F2 H 16/32, F3 H 6/12); a managed
exit (break-even at +1R, or 50% partial at +1R); F1 restricted to PIT ranks 41-100 (the lag is longest in small
coins); threshold steps one notch either side (k 3/4/5, vz 3/4/5); and family-4 gates: shared-regime gate, fast-bear
gate and BTC-volatility-state gate, each choosing only cells whose design mean R is positive on >= 30 trades. A gate
is a version.

## Finalists (at most 3) and the pass rule (D-188; stricter where marked)
- Design pass: >= 30 trades and >= 20 distinct signal days; mean R > 0; day-clustered bootstrap (5,000 draws) 5th
  percentile of mean R > 0; profit factor >= 1.2; mean R > 0 at 2x costs; beats both controls: the real mean R is
  above the 95th percentile of 200 control means (stricter than "beats").
- Finalists: the versions that pass every design check, best by bootstrap 5th percentile, one per family, at most 3.
  If none passes, up to 3 versions (the best design version per family by bootstrap 5th percentile) get one
  validation read labelled "descriptive, not a finalist", so a null is backed in both splits.
- Validation pass: >= 30 trades; mean R > 0; mean R > 0 at 2x costs; profit factor >= 1.1; positive without its best
  3 coins and without its best 10 days; real mean R above the 95th percentile of the in-regime random control; positive
  in at least 3 of the validation years it traded (2026 counts with 10+ trades).
- One validation read per finalist. No change after it.

## Controls (both, 200 draws each)
(a) Random entries: for each real trade, a random bar of the same coin with the same UTC hour, same shared-regime
label, same split and the coin a member that month; same side, same entry type, same stop distance in % of the
signal close, same target and time exit (F3: same hedge and stop unit). (b) Shifted signal: each real signal moved by
a random 1 to 7 whole days (same time of day), same coin and everything else; a shift landing outside membership or
data is redrawn up to 10 times, else dropped.

## Monte Carlo and demo account
- Day-clustered bootstrap of the trade list (5,000 draws of signal days with replacement): 5th/50th/95th percentile of
  mean R, total R, max drawdown at 0.25% and 1% risk; chance of -5R before +5R.
- Demo: 100,000 USDT, fixed risk 0.25% and 1% of the initial equity a trade, `config/risk.yaml` limits: open risk <=
  5%, no new entry on a day after realized losses reach 3%, drawdown halt at 15% (the date it would halt is reported
  and the result after halting shown), one position per coin. Bucket and position caps are not applied (paper
  convention D-108); the mean notional per trade is reported so the lead sees the leverage. Same-time entries are
  ordered at random (200 shuffles; 5th/50th/95th percentile reported). 1x and 2x costs.

## Hard checks
Causality: for one signal per family, features recomputed on data truncated at the signal bar must match. Simulator:
reconciled with `edgewise.backtest.engine.run` on shared trades (`reconcile.py`). Bar sanity by coin and year (flat
bars, zero opens, missing bars, duplicates) before any result.
