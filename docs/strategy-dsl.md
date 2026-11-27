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

## Functions (128)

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
`poc(n,bins)` (rolling volume-profile point of control) ·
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

**Per-stock context, IDX** (`data/foreign.py`; note: IDX Foreign Accumulation)
`foreign_net(n)`: foreign investors' net buy over the last `n` sessions as a fraction (-1 to 1) of the stock's traded value over
the same sessions. `foreign_buy_days(n)`: how many of the last `n` sessions had foreign net buying. From the exchange's daily
summaries (history from 2021-11-23; refreshed with the Brief's data). A daily bar reads its own session (published after the
close, fill at the next open); an intraday bar reads the sessions before its own day. NaN, so the rule is false, where there is
no reading: other markets, a stock the exchange files do not have, synthetic data. Example: `foreign_net(20) >= 0.05`.

**Statistics (quant)**
`zscore(x,n)` `pct_rank(x,n)` `efficiency(x,n)` (Kaufman ER: 1 = clean trend, 0 = noise) · `ha_close()`
`vratio(x,q=5,n=250)` (variance ratio of q-bar log changes over n bars: above 1 = moves persist, below 1 = they reverse; see vault: Variance Ratio and Hurst) · `autocorr(x,n=60,lag=1)` (rolling autocorrelation of 1-bar returns)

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
| `exit_when` / `exit_short_when` | expression; exits at next open when true |

Stop and target are checked inside each bar. If both are touched in the same bar, the **stop** is assumed (conservative).
Gaps through the stop fill at the open.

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
