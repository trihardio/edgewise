# Strategy DSL: write rules, get a backtest

A strategy is one YAML file in `strategies/`. Start from `strategies/_template.yaml`
(`make strategy name="My Idea"` creates one plus its vault note).

```yaml
indicators:            # name: expression (evaluated in order)
  ema_fast: ema(close, 20)
long:
  rules: [close > ema_fast, sweep_low(3)]          # ALL must be true
  confluences: {min_score: 2, items: [{name: In discount, when: "discount(50)", weight: 1}]}
exit: {stop: {type: atr, mult: 1.5}, target: {type: rr, value: 2}}
```

**`summary:`** (optional top-level key) is 2 to 4 plain sentences for the Strategies page: market, symbol and timeframe,
entry trigger, stop, target or exit, time stop. It must say what the rules say. Without it the page shows a text built
from the rules. The engine ignores it.

**Timing:** every expression is evaluated on the bar's **close**; entries fill at the **next bar's open**.
Every function is tested for lookahead (`tests/test_strategy_engine.py::test_every_function_is_causal`).

## Expressions
- Prices: `open high low close volume` · your indicator names · numbers · strings in quotes
- Math `+ - * / % **` · compare `> >= < <= == !=` (chains like `30 < rsi14 < 70` work)
- Logic `and or not` · functions below. Nothing else is allowed (sandboxed).

## Functions (130)

**Moving averages & trend**
`sma(x,n)` `ema(x,n)` `wma(x,n)` `hma(x,n)` `dema(x,n)` `tema(x,n)` · `macd(x,12,26,9)` `macd_signal(x)` `macd_hist(x)` ·
`adx(n)` `plus_di(n)` `minus_di(n)` · `supertrend(n,mult)` `supertrend_dir(n,mult)` (+1/−1) ·
`tenkan()` `kijun()` `senkou_a()` `senkou_b()` (Ichimoku; chikou omitted, it looks ahead) ·
`donchian_upper(n)` `donchian_lower(n)` `donchian_mid(n)` · `linreg_slope(x,n)`

**Momentum / oscillators**
`rsi(x,n)` `stoch_k(k,d,smooth)` `stoch_d(…)` `stoch_rsi_k(x,rsi_n,stoch_n,k,d)` `stoch_rsi_d(…)` (0-100; TradingView defaults 14,14,3,3) `cci(n)` `williams_r(n)` `roc(x,n)`

**Volatility**
`atr(n)` `bb_upper(x,n,k)` `bb_lower(x,n,k)` `bb_width(x,n,k)` `keltner_upper(n,mult)` `keltner_lower(n,mult)`
`squeeze(n)` (BB inside KC) · `hist_vol(x,n,periods_per_year)` (close-to-close)
Range-based, annualised % over `n` bars (`ppy` = bars per year: 365 daily crypto, 2190 for 4h, 242 IDX daily, 252 US daily;
`ta/volatility.py`, measured in the vault note Volatility Estimators): `yz_vol(n,ppy)` Yang-Zhang (drift- and gap-robust;
n ≥ 2) · `gkyz_vol(n,ppy)` Garman-Klass with the opening jump (best mean forecasting rank on BTC, ETH, BBCA, BBRI, TLKM,
SPY) · `rs_vol(n,ppy)` Rogers-Satchell (drift-robust, misses opening gaps; reads 0 on a bar that opens at one extreme and
closes at the other) · `gk_vol(n,ppy)` Garman-Klass (best on crypto, where there are no gaps) · `parkinson_vol(n,ppy)`
(high-low only; overstates in a strong trend). On IDX and US the range-only ones read 13–21% below close-to-close
because they miss the overnight move.

**Volume & flow**
`vwap(n)` (rolling) · `avwap('D'|'W'|'M')` (anchored, resets each period) · `obv()` `mfi(n)` `cmf(n)` `rvol(n)` ·
`poc(n,bins)` (rolling volume-profile point of control) · `vah(n,bins,pct=70)` `val(...)` (value area high / low: the range around the POC holding pct % of the last n bars' volume, grown one heavier neighbour bin at a time; NaN with no volume; platforms differ by up to a bin) ·
`bar_delta()` `cvd(n)`: **estimates** from OHLCV (close location × volume). Real delta/CVD needs trade data (`data.trades`, Phase 3).

**Market structure & liquidity (ICT / SMC)**
`swing_high(n)` `swing_low(n)`: last *confirmed* swing level (known n bars after the pivot) ·
`bos_up(n)` `bos_down(n)`: break of structure ·
`sweep_low(n)` `sweep_high(n)`: wick through the last swing, close back inside (liquidity sweep / Judas) ·
`fvg_bull(lookback)` `fvg_bear(lookback)`: an FVG formed recently · `in_fvg_bull(lookback)` `in_fvg_bear(lookback)`: price is back inside the latest FVG ·
`equal_highs(n,tol)` `equal_lows(n,tol)`: EQH/EQL resting liquidity ·
`discount(n)` `premium(n)` `range_pos(n)` (0 = range low, 1 = range high) ·
`pdh()` `pdl()` `pdc()` `pwh()` `pwl()`: prior day/week high/low/close

**Levels**
`pivot('p'|'r1'|'s1'|'r2'|'s2'|'r3'|'s3', 'D'|'W')` (classic floor pivots) ·
`fib(level, n, 'up'|'down')`: retracement of the last n-bar range (`fib(0.618,100)`, golden pocket 0.618–0.705) ·
`fib_ext(level, n, dir)`: extensions (1.272, 1.618, 2.0) as targets

**Candlesticks & trend lines** (`ta/candles.py`, `ta/lines.py`; notes: Candlestick Patterns, Trend Line)
`candle(name, trend)`: True on the last bar of a pattern. Names: `hammer` `inverted_hammer` `hanging_man`
`shooting_star` `marubozu_bull` `marubozu_bear` `doji` `dragonfly_doji` `gravestone_doji` `spinning_top`
`engulfing_bull` `engulfing_bear` `piercing` `dark_cloud` `tweezer_bottom` `tweezer_top` `morning_star` `evening_star`
`three_white_soldiers` `three_black_crows`. `trend` (default 10) is the look-back of the prior-trend test for the
reversal patterns; 0 turns it off ·
`body_pct()`: body as % of the range (0–100) · `shadow_ratio()`: upper shadow ÷ lower shadow ·
`range_norm(n)`: range ÷ ATR(n) (above 1 = a big candle for this instrument) ·
`trendline('up'|'down', n)`: price of the line through the last two confirmed swing lows (rising) or highs (falling);
NaN when they do not slope that way. Third touch: `low <= trendline('up') + 0.25*atr() and close >= trendline('up')`

**Harmonic & AB=CD zones** (`ta/harmonic.py`; [[Harmonic Patterns]]), on a zigzag of confirmed `n`-bar swings:
`harmonic_zone('bull'|'bear', n)`: True on a bar that trades into the completion zone (PRZ) of any of the nine patterns
the last four swings X A B C still allow, and closes at or above its bottom ('bull'; the reverse for 'bear') ·
`abcd('bull'|'bear', n)`: the same for AB=CD: C retraced 0.382-0.886 of AB, D where CD is 1.0-1.272 x AB beyond C.
Elliott waves have no detector; write them from these pieces, e.g. wave 2 then 3:
`highest(in_fib_zone(0.5, 0.786, 5), 15) > 0 and bos_up(5)` (see `strategies/*elliott*`).

**Zones & levels** (`ta/zones.py`; notes in `vault/10-Strategies/Concepts/`)
`in_ob_bull(n,lookback,max_age)` `in_ob_bear(...)`: price back in the order block (last opposite candle before a BOS) ·
`breaker_bull(n,lookback,max_age)` `breaker_bear(...)`: a bearish (bullish) order block that a bar closed above (below) is now support (resistance); true on later bars that retest it from above (below) and close back on its side, until a close through the far side or max_age bars. Only the close through the block is tested, not a following shift in structure ·
`in_demand(k,base,max_age,fresh)` `in_supply(...)`: base left by an impulse ≥ k×ATR (fresh = first touch only) ·
`support(n,tol,touches)` `resistance(...)` (level value) · `near_support(...)` `near_resistance(...)` ·
`sr_flip_bull(n,tol,touches,within)` `sr_flip_bear(...)`: broken level retested from the other side ·
`breakout_retest_bull(n,tol,within)` `breakout_retest_bear(...)`: first return to the untested area after a BOS ·
`cisd_bull(min_run)` `cisd_bear(min_run)`: close beyond the first open of the last opposite-candle run ·
`fib_retrace(n,dir)` (0 = leg end, 1 = leg start, on real swing points) · `in_fib_zone(lo,hi,n,dir)` ·
`golden_zone(n,dir)` (0.618–0.65) · `fib75(n,dir,width)` (0.725–0.775) ·
`poi_bull(n,sweep)` `poi_bear(...)` (OB or FVG or fresh demand/supply; `sweep>0` also needs a recent sweep) ·
`aoi_bull(n,tol,touches)` `aoi_bear(...)` (broad multi-touch S/R area)

**Time & sessions**
`session('asia'|'london'|'ny_am'|'silver_bullet_am'|'london_close'|'ny_pm')` (windows in `config/markets.yaml`) ·
`hour(tz)` `weekday(tz)` (e.g. `hour('Asia/Jakarta') == 9`) ·
`day_high(tz)` `day_low(tz)`: running high/low of the current calendar day in `tz` (resets at local midnight; on the
last bar of a day it is that whole day's range, the "previous 24 hours" at the next 00:00)

**Market context** (`data/breadth.py`; note: Market Breadth)
`breadth(n)`: the share (0 to 1) of all IDX stocks that closed above their own `n`-day average, `n` = 20, 50 or 200.
A daily bar reads its own session; an intraday bar reads the session before it (no lookahead). It reads a local table:
`make breadth` rebuilds it (free daily bars, about 2 minutes) and a stocks batch refreshes it when it is over a day old.
Bars past the table's last session read NaN, so a stale table blocks entries. Market filter: `breadth(50) > 0.5`.
`regime(market)` (`data/regime.py`, round 14, D-188): +1 bull, 0 mixed, -1 bear for `"idx"` (IHSG) or `"crypto"`
(BTCUSDT daily). bull = close > SMA200 and SMA50 > SMA200, bear = both below, else mixed; NaN before 200 sessions.
Same timing as `breadth` (daily bar: its own session; intraday bar: the session before its day) and the same
labels as `scripts/research/round14/regimes.py`. Bear-only rule: `regime("idx") < 0`; not in bear: `regime("crypto") >= 0`.
`btc(expr)` (crypto; `strategies/expr.py`): `expr` evaluated on Binance spot BTCUSDT bars of the same bar size (15m, 1h,
4h or 1d), read at each bar's close from the BTC bar stamped at or before it (closed by then, no lookahead). BTC is the
market factor for alts: `btc("close > sma(close, 200)")` for alt longs, `btc("close < sma(close, 200)")` for shorts.
BTCUSDT itself reads its own bars; synthetic bars read an offline BTC path. NaN (rule false) before BTC has history.
`xrank(expr)` (crypto, 2026-11-28): the rank (1 = highest) of `expr` for this coin among its peer coins at the same bar
close, for cross-sectional momentum: `xrank("roc(close, 14)") <= 5`. Peers are today's Binance top 40 (live use; a
research harness may pass a point-in-time membership by month, and a coin outside that month's list reads NaN). Each
peer is read on its bar with the same stamp; a peer without that bar is left out, never read from a later bar.
Synthetic bars rank against 5 offline peers. Timing tests: `tests/test_xrank_funding.py`.
`funding(n)` (crypto, 2026-11-28): the mean funding rate of the coin's Binance USDT-M perpetual over the last `n` days,
in % per 8 hours (total paid by a long / 3n), from settlements stamped strictly before the bar's close (public
`fapi/v1/fundingRate`; `BINANCE:PEPEUSDT` reads `1000PEPEUSDT`). NaN with no perp history, so write a filter as
`not (pct_rank(funding(7), 180) > 90)` to let coins without a perp through. Synthetic bars read an offline path.
`taker(n)` (crypto, 2026-11-29): the share (0 to 1) of the last `n` bars' volume that was bought at market, weighted by
volume. Only Binance perpetual candles (`BINANCE:XXXUSDT.P`) carry it. On spot, Bybit and stocks it is NaN, so a rule that
needs it is never true. Read it against the coin's own normal: `zscore(taker(4), 168) > 0.5`. Synthetic bars use the
close's place in the bar instead.
`basis(n)` (crypto, 2026-12-05, round 7): the mean of the hourly premium-index closes of the coin's Binance USDT-M perp
(its premium over the index, in %) over the hours that closed inside the last `n` days up to the bar's close; flat
hours (no samples) are skipped. `basis(1 / 24)` is the last closed hour. Public `fapi/v1/premiumIndexKlines`, perps
mapped as in `funding()`. NaN with no perp or before its history. Not `premium(n)`, which is the range position above.
`listing_age()` (crypto, 2026-12-05, round 7): whole days since the coin's first Binance spot daily bar (0 on that
day). A trading halt or token swap does not restart the count. A perp reads its coin's spot pair (public
`api/v3/klines`, read once a day per coin). NaN with no spot pair. Timing tests: `tests/test_basis_listing_age.py`.
`delisting_notice()` (crypto, 2026-12-07, round 10): true on the one bar whose close is the first bar close at least
5 minutes after Binance announced it will delist the coin's spot pairs or its USDT-M perp, so the next open is the
first one a trader can act on. Binance perps only (`BINANCE:XUSDT.P`); false on other venues, without a notice, and
when the notices cannot be read. Monitoring Tag notices do not count. Source: Binance's announcement feed, catalog
161 (`data/binance_notices.py`; notices from 2022-02-17, read once a minute, texts kept on disk).
`notice_atr(n=24)`: on that bar, the mean true range of the `n` bars that had closed when the notice came, so the
notice's own bar never widens a stop; NaN on every other bar. Timing tests: `tests/test_delisting_notice.py`.

**Per-stock context, IDX** (`data/foreign.py`; note: IDX Foreign Accumulation)
`foreign_net(n)`: foreign investors' net buy over the last `n` sessions as a fraction (-1 to 1) of the stock's traded value over
the same sessions. `foreign_buy_days(n)`: how many of the last `n` sessions had foreign net buying. From the exchange's daily
summaries (history from 2021-11-23; refreshed with the Brief's data). A daily bar reads its own session (published after the
close, fill at the next open); an intraday bar reads the sessions before its own day. NaN, so the rule is false, where there is
no reading: other markets, a stock the exchange files do not have, synthetic data. Example: `foreign_net(20) >= 0.05`.

**Statistics (quant)**
`zscore(x,n)` `pct_rank(x,n)` `efficiency(x,n)` (Kaufman ER: 1 = clean trend, 0 = noise) · `ha_close()`
`vratio(x,q=5,n=250)` (variance ratio of q-bar log changes over n bars: above 1 = moves persist, below 1 = they reverse; see vault: Variance Ratio and Hurst) · `autocorr(x,n=60,lag=1)` (rolling autocorrelation of 1-bar returns) · `hurst(x,n=250,max_lag=100)` (rolling Hurst exponent of log price: above 0.5 = moves persist, below = they reverse; the estimate is biased on short windows and noisy bar to bar, the Quant tab's `hurst` is the same number) · `half_life(x,n=100)` (bars for a level `x`, e.g. `close - sma(close, 50)`, to close half its gap to the mean; NaN when it does not revert or the half-life is over n/2)

**Helpers**
`crosses_above(a,b)` `crosses_below(a,b)` `rising(x,n)` `falling(x,n)` `prev(x,n)` `highest(x,n)` `lowest(x,n)`
`abs(x)` `min(a,b)` `max(a,b)`. Use `highest(bool_rule, n) > 0` for "happened within the last n bars".

## Exits
| key | options |
|---|---|
| `stop` | `{type: atr, length: 14, mult: 1.5}` · `{type: percent, value: 2}` · `{type: expr, value: "close - swing_low(3)"}` (distance from close) |
| `target` | `{type: rr, value: 2}` · `{type: percent, value: 5}` · `{type: atr, mult: 3}` · `{type: none}` |
| `time_stop_bars` | close after N bars (the hard limit) |
| `soft_time_stop_bars` | after N bars, close at the next open on the first close in profit (`time_stop_bars` still applies) |
| `exit_when` / `exit_short_when` | expression; exits at next open when true. `exit_when` closes longs only and `exit_short_when` shorts only, so `validate` refuses `exit_when` on a strategy with no long side |
| `manage.partials` | partial take-profits: `[{at_r: 1, pct: 50}]` closes 50% at +1R; the rest runs on. `pct` adds up to 100 or less |
| `manage.breakeven_at_r` | after this many R, the stop moves to the entry price plus costs |
| `manage.lock` | SL+: `[{at_r: 2, to_r: 1}]` moves the stop to +1R after +2R. Any number of steps; `to_r` below `at_r` |
| `manage.take_early` | `{long: "rsi(close, 14) > 75", short: "…", min_r: 1}`: exits at the next open when the rule is true on a close at least `min_r` in profit |
| `manage.trail` | `{length: 14, mult: 3, after_r: 2}`: an ATR stop behind the best price, after `after_r` |

Stop and target are checked inside each bar. If both are touched in the same bar, the **stop** is assumed (conservative).
Gaps through the stop fill at the open. Stop moves under `manage` use closed bars and apply from the next bar; partials
fill inside the bar, after the stop check. An unknown or impossible `manage` setting is refused when the file loads.
Managing a trade changes its win rate and the size of its wins. It cannot give an edge to an entry that has none.

A paper trade opened from a Screener setup with a market order runs these exits too (D-128): the exit rule, early
profit, time limits, partials, break-even, SL+ and the trailing stop. Rules checked at a candle's close use the
strategy's own candles; stops, targets and partials use the finer paper candles. With `target: {type: none}` the trade
has no target. It keeps a copy of the file, so editing the strategy later does not change it (`docs/api.md`, Paper
broker).

## Tested list (`universe`)
Optional. `universe: ndx100` (any batch universe name) limits the Screener's scan to that list, because the strategy was
tested on no other stocks. A batch run still uses the universe you choose, so test any other list before removing it. With an
unknown name, the strategy scans nothing and the scan reports it.

## Coin size (`coin_ranks`, crypto)
Optional. How the strategy did on coins of different size, ranked by the money traded over the last 30 daily bars on
Binance perpetuals (1 = the most; dead coins included). Groups run from the biggest coins down; each has the last rank
it covers (`to`, null for all the rest) and a `result`:

```yaml
coin_ranks:
  - {to: 40, result: supported, trades: 49, win_pct: 59.2, breakeven_pct: 45.4, avg_r: 0.153, avg_r_without_best_3: 0.006, period: 2025-26}
  - {to: 200, result: failed, trades: 170, win_pct: 42.4, breakeven_pct: 46.6, avg_r: -0.058, avg_r_without_best_3: -0.107, period: 2025-26}
  - {to: null, result: unknown, trades: 552, win_pct: 42.2, breakeven_pct: 41.9, avg_r: 0.005, avg_r_without_best_3: -0.022, period: 2025-26}
```
`result` is `supported` (the test's rule was met, which is not proof of an edge), `failed` or `unknown`. The scan shows the coin's group as `size_test` on each crypto row (a
coin without a Binance perpetual, or one past the last group, is `unknown`; `unavailable` means missing Binance candles
could change its group, and the bot skips it). A `failed` group caps the trade grade at D,
and the forward-testing bot skips it; Rassam's Paper buttons can still open it. The groups are evidence from a test
(design period first, then one look at the held-out period): do not write or edit them by hand without a new test. See
`strategies/crypto-crash-rebound-v2.yaml`.

## Young coins (`min_bars`)
Optional. The Screener's scan skips a coin with fewer than 60 bars on the strategy's timeframe. A strategy for coins in
their first weeks sets the fewest bars its rules can read, for example `min_bars: 6` for a 5-day high. See
`strategies/crypto-listing-decay-short.yaml`. Its batch grade needs a date split, because a share of each coin's
bars puts every early trade in-sample: `edgewise batch FILE --universe binance_all --oos-from 2024-07-01` makes every trade
entered from that date out-of-sample.

## Explain (the Strategy panel)

`explain:` lists what has to happen, in order. The Strategy Tester's right column shows each step and opens its
concept card (sketch, what it is, a real chart where the same detector fired) from `config/concepts.yaml`.

```yaml
explain:
  - concept: liquidity-sweep          # an id from config/concepts.yaml, or null (stops, targets, raw conditions)
    role: rule                        # rule | filter | confluence | entry | exit
    text: >-
      Within the last 48 bars a candle wicked under the last confirmed swing low and closed back above it.
```

Every concept whose DSL function the file calls must have a step (`tests/test_explain.py`). A new concept goes into
`config/concepts.yaml` (brief, sketch with a `check:` the real detector must pass) and gets a builder in
`scripts/concept_examples.py`; then `make concepts c=<id>`.

## Costs
`costs: market` uses `config/markets.yaml` (IDX buy/sell fees + 100-share lots, crypto taker fees + slippage by
`crypto_tier: majors|alts|memecoins`). Or override: `costs: {fee_pct: 0.1, slippage_bps: 5, lot_size: 0}`.

## Commands
```bash
make strategy name="London Sweep FVG"                      # new YAML + vault spec note
make validate s=strategies/london-sweep-fvg.yaml           # every rule runs? fires at least once?
make backtest s=strategies/london-sweep-fvg.yaml           # IS / OOS / 2× costs, gates, vault report
make backtest s=… symbol=IDX:BBRI tf=1d                    # override symbol / timeframe
make backtest-plot s=…                                     # backtesting.py interactive HTML chart
make demo                                                  # offline example on synthetic data
```
In Claude Code (VS Code): `/new-strategy <describe it in words>` writes the YAML for you; `/backtest <file>` runs and critiques it.

## Sniper limit entries (`entry.limit`)
A signal strategy can enter with a limit order instead of at the next open (D-136):

```yaml
entry:
  limit: {at: 0.5, within_bars: 3}   # limit halfway from the signal close to its stop, live for 3 bars
```

- The stop and the target keep the prices the signal set (from the signal close), so the stop distance shrinks to
  `(1 - at)` of the signal's and the R:R grows. Size is from the risk at the new, smaller stop.
- Live from the bar after the signal. Fills at the limit, or at the open when the bar opens through it (no slippage:
  a resting order). Cancelled when it expires, when a bar opens past the stop, or when the price reaches the target first.
- The fill bar: its stop side counts (worst case), its target and partials do not (that high or low may have come
  before the fill), and its best price for break-even and trails is its close.
- `Result.meta["limit"]` counts placed, filled, expired, ran_to_target and gapped_past_stop.
- Measured 2026-12-03 on the crypto strategies (BTC, ETH, SOL): worse out of sample on 4 of 5. The exception, Trend
  Donchian at 0.5×3 (+3.2R vs -0.5R on 15 trades vs 30), lost in sample and its other limit versions lost both. The
  trades that come back to the limit are mostly the losers; the winners leave without it. See the vault note "2026-12-03 Sniper limit
  entries and the bot guard".
- Not in the live scan or paper orders yet: a strategy that uses it would be scanned as a market entry. Wire it there
  before giving one a forward test.

## Buy-stop entries (`entry.stop`)
A signal strategy can enter with a stop order above the signal bar instead of at the next open (D-164):

```yaml
entry:
  stop: {within_bars: 2}   # buy stop one tick above the signal bar's high, live for 2 bars
```

- Long: a buy stop at the signal bar's high plus one tick (IDX price bands; other markets: the high itself). Short: a
  sell stop at its low minus one tick. Live from the bar after the signal for `within_bars` bars. No fill, no trade.
- Fills at the order's price, or at the open when the bar opens through it, plus slippage (a triggered stop is a
  market order). The stop and the target keep the signal's distances, measured from the fill.
- The fill bar: its open came before the fill, so nothing exits at it; its low (long) may have too, and counts as a
  stop (worst case). Its high counts: the price passed the order on the way there.
- Nothing else is placed on that symbol while the order is live.
- `Result.meta["stop"]` counts placed, filled, expired and gap_fills (filled at an open above the order).
- Measured 2026-12-05 on seven IDX strategies (vault note "2026-12-05 Strategies round 8, new sources and
  structure", section 5): the account's median return rose on 5 of 7 on 2018-2026, and on 3 of the 4 held-out looks
  (2015-2017) with win rates 6 to 11 points higher. One extra tick paid on every fill removes most of the design gain.
- Live since 2026-12-05 (D-165) for IDX strategies on daily bars. The Screener's scan plans the order (`plan.entry` is
  the order's price, `plan.entry_stop` its sessions), and the Paper button and the IDX forward-testing bot place it as
  a paper stop order (`forwardtest/broker.py`). It lives `within_bars` trading days after the signal bar's day, counted
  from the bars, so a holiday costs it no session, then ends unfilled. A setup whose price has already traded through
  goes in at market, unless the price is `forward_bot.late_r` or more away. The strategy's own exits run on the trade.
- Still not live on other markets or bar sizes, and never in the Screener hunt (its plan enters at the close): there a
  strategy that uses it is left out, as with `entry.limit` and `entry.confirm`.

## Lower-timeframe confirmation entries (`entry.confirm`)
A signal strategy can wait for a confirmation on a lower timeframe before it enters (instead of `entry.limit`, not with it):

```yaml
entry:
  confirm:
    tf: 1h                     # the lower timeframe (Binance spot: 5m to 4h back to each coin's listing)
    within_bars: 24            # how many of its bars to wait, counted from the signal close
    trigger: "bos_up(3)"       # a DSL rule on the lower-timeframe bars, true at a bar's close
    stop: "close - lowest(low, 12) + 0.1 * atr(14)"   # stop distance on those bars: an expression, or like exit.stop
    trigger_short: "bos_down(3)"                       # required when the spec has a short side
    stop_short: "highest(high, 12) - close + 0.1 * atr(14)"   # default: stop
```

- Only lower-timeframe bars that open at or after the signal bar's close count. On the first one whose `trigger` is
  true at its close, the trade enters at the next lower-timeframe open (with slippage). Its stop is that bar's `stop`
  distance from the entry, never wider than the signal's own stop; the target keeps the signal's price (none stays none).
- Cancelled when the signal's stop or target trades first, when the entry open is past either, or after
  `within_bars` bars without a trigger. Nothing else trades while it waits.
- The entry bar (signal timeframe) counts only the lower-timeframe bars from the fill on for its stop, target and
  partials. `entry_time` and funding still start at that bar's open (funding slightly overstated).
- `Result.meta["confirm"]` counts signals, filled, expired, stopped_out, ran_to_target, gapped_past_stop and no_data
  (no lower-timeframe bar inside the next bar). `engine.run(..., ltf=bars)` takes the bars; otherwise they load from
  the symbol.
- R is the smaller stop, so ΣR and the break-even win rate are not comparable with the plain version: compare the
  return and drawdown. Measured 2026-12-03 on the crypto strategies (BTC, ETH, SOL; 4h/1h on the daily ones, 15m/5m
  on ICT): no variant passed the gates. In sample the win rate fell on every daily variant. Each daily variant that
  made more than plain out of sample also had a deeper drawdown, because a smaller stop buys a bigger position. See
  the vault note "2026-12-03 Lower-timeframe confirmation entries".
- Not in the live scan or paper orders yet: wire it there before giving one a forward test.

## Stop-order strategies (`orders:`)
For ideas that work with **pending orders** instead of signals on bar close (daily range breakouts, opening-range
stops). A spec with an `orders:` block (and no `long:`/`short:`) runs in `backtest/orders.py`; specs without it run
exactly as before. Example: `strategies/gold-daily-range-breakout.yaml`.

```yaml
orders:
  place_at: "00:00"          # when the orders are placed, every day. QUOTE the time: unquoted 16:58 is read as a number
  place_tz: UTC              # time zone of place_at (default UTC)
  flat_at: "16:58"           # close every open leg and cancel every unfilled order at this time
  flat_tz: America/New_York  # time zone of flat_at (default place_tz). DST-aware: 16:58 NY = 21:58 UTC in winter, 20:58 in summer
  when: "weekday('UTC') <= 3"   # optional: no orders today unless true (read like the levels, see below)
  long:                      # buy stop. Leave `long:` out for a short-only strategy
    entry: day_high('UTC')   # price of the stop order (any expression)
    stop: day_low('UTC')     # price of the stop loss (any expression), absolute level, not a distance
  short:
    entry: day_low('UTC')
    stop: day_high('UTC')
exit: {target: {type: rr, value: 2}}   # target measured from the ACTUAL fill: fill + 2 * (fill - stop)
```

- **No lookahead:** `entry`, `stop` and `when` are read on the last bar that had CLOSED at `place_at`
  (for 1h bars and 00:00 UTC that is the 23:00 bar). `pdh()` would be the wrong tool here (on that bar it is the day
  before); use `day_high()`/`day_low()`, which on that bar are the full range of the day that just ended.
- **Independent legs (no OCO):** a fill never cancels the other order. Both legs can be open at once. Each order is
  one-shot: after its leg closes it is not re-armed that day. Sizing is `risk_per_trade_pct` per leg, so a day can
  lose two legs (2% at 1% risk): check it against `config/risk.yaml` `max_daily_loss_pct`.
- **Fills:** a bar whose open is already beyond the stop-order level fills at the open (worse than the level);
  otherwise at the level. Slippage and fees as in Costs. A level that is on the wrong side of its stop skips the leg.
- **Ambiguity rule:** if a bar fills an order AND touches that leg's stop, the stop is assumed hit (worst case) and the
  bar is counted (`ambiguous_entry_bars`; the trade row has `ambiguous: true`). A gap fill is never ambiguous. A bar
  that touches both stop and target of an open leg takes the stop (as everywhere in the engine) and is counted
  (`stop_and_target_same_bar`). Both orders can trigger in one bar: both legs open.
- **Flat time:** the bar that contains `flat_at` is the last active bar. Fills and exits inside it are simulated as
  usual, then open legs close at that bar's **close** (up to one bar length after `flat_at`, the bar-size limit;
  on 5m bars it is 17:00 for a 16:58 flat). Exit reason `flat_time`. Unfilled orders are cancelled
  (`legs_cancelled_unfilled`). Days with no bars (weekends, holidays) place nothing.
- **Result:** one trade row per leg (`side`, `entry_time`, `r`, `reason`, `ambiguous`, `day`). `Result.meta["orders"]`
  holds the day and fill counters and `meta["daily"]` one row per day; the vault report prints them under "Stop orders"
  with long vs short legs, range size and days beyond the daily loss limit. `make validate` checks the keys and
  that at least one order is placed on the data. `make improve` works (`params:` placeholders fill `when`/levels).
- Not modelled: queue position, requotes, a CFD's own spread schedule, swap/financing, margin calls.
