# IDX round 12: pre-registration (written 2026-12-10, before any round 12 result was read)

Asked: Rassam, 2026-12-10 (overnight, asleep): "improve all of the models ... improve all strategies and make all of
them profitable with high win rate. look at all positions, all profits and losses, look at chart move and confluences
and use knowledge to strengthen and make the trades a lot better" and "i want it to have a lot and huge changes from
previous models". Workstream W2 of the overnight team: IDX strategies. Paper only; live execution stays off.

"Profitable with high win rate" is a target, never a label. Every win rate is shown beside its break-even win rate and
its trades per year. Nothing here raises a win rate by starving trades: every filter below carries a minimum share.

## What is spent, and how this round works around it
- Every IDX daily strategy rule was tuned on entries 2018-2026 (rounds 1-9) and looked at on 2009-2017 (round 6), and
  on 2015-2017 three more times (rounds 7, 8, 9). So **every year of the cached window (2009-01-01 to 2026-11-27) is
  spent for the existing rules.** The 8 sessions since (to 2026-12-09) are too few for anything.
- Consequence, declared: absolute figures of the existing strategies on any of these years are in-sample for their
  rules and flattered by selection. What this round can still measure honestly is the **difference** a new, fixed layer
  makes on the same trades, when the layer itself was never fitted on the year it is judged on:
  - the meta-model is judged only by **walk-forward** (each test year predicted by a model fitted on earlier trades,
    purged and embargoed), with every setting fixed below. One run, no reselection.
  - the new families (N1, N2) were never run on IDX, so their years are fresh for them; N1 is one fixed walk-forward,
    N2 has a design set and one holdout look.
  - managed exits are variants of spent rules: selection on 2018-2026, then one look at 2009-2017 per kept variant
    (the fourth look at 2015-2017 for the parents, declared; the variants themselves are new).
- Survivorship: the universe is today's All IDX listing (delisted stocks are missing), as in every earlier round.
- Yahoo's IDX `open` is a copy of the close on most liquid bars before 2015 (round 6). Rules that read `open` are wrong
  there; fills at the open happen near the next close. Shown, not fixed.

## Data and engine (all parts)
- Yahoo daily bars cached for 2009-01-01 to 2026-11-28 (end exclusive; 840 IDX symbols on disk), the round 6 harness's
  `bars()` and `universe()` (pump-reviewed stocks skipped), `batch.stock_spec` in swing mode with the clean filter's
  entry rules, the real `engine.run`. IDX costs from `config/markets.yaml` (buy 0.15%, sell 0.25%, 10 bps slippage a
  side, 100-share lots, tick bands). Breadth: `data/cache/breadth_idx.csv`. IHSG: `IDX:COMPOSITE` daily.
- One pass per stock runs every strategy and every exit variant on the same bars (`collect.py`).

## Primary strategies (the meta-model's pool)
The six alive IDX daily strategies: `idx-52w-high-hold-v10`, `idx-52w-high-hold-alt-v4`, `idx-calm-uptrend-v5`,
`idx-elliott-wave3-swing-v11`, `idx-near-high-squeeze-release-momentum`, `idx-turtle-breakout-sweep`.
Left out, with the reason: `idx-foreign-accumulation` (its foreign-flow input starts 2021-11, so walk-forward has
nothing to train on before 2023); the eight `idx-intraday-*-v3` (hourly, Yahoo keeps 730 days, spent per D-093);
retired and rejected files (same signals as their successors).

## Part 1: trade anatomy (descriptive only)
All trades of the six strategies, 2009-2026, by entry year band. Winners vs losers by: each scan confluence flag at the
signal bar, MFE/MAE in R, bars held, breadth(50) band, IHSG above/below its 200-day average, sector, 20-day traded
value band, rvol band, distance to the 52-week high, ATR%. **The anatomy does not choose the meta-model's features:**
the feature list below is fixed now, before the anatomy is read.

## Part 2: meta-labeling (the new model)
- **Label.** y = 1 when the primary trade's net R (the engine's `r`, after fees and slippage) is above 0, else 0. The
  strategy's own exits are its barriers (stop, exit rule, time stop); trades still open at the end of data are dropped.
  A triple-barrier label (+2R, the stop at -1R, 20 sessions) is computed and reported only, never trained on.
- **Signal bar.** The last bar before the fill where the strategy's long entry was true (within `within_bars` for buy
  stops, the bar before the fill otherwise). Every feature is read at that bar's close or earlier.
- **Features (fixed list: 23 numeric and the strategy one-hot):**
  - stock, from its own bars: log rvol (volume / mean of the 20 sessions before), ATR(14) % of close, the percentile of
    that ATR% in its last 250 sessions, close / SMA200 - 1, close / 250-session closing high - 1, return over 5, 20, 60
    and 252 sessions, log10 median traded value of 20 sessions, RSI(14);
  - the scan's six chart confirmations as 0/1 (`hunt.confirmations` on the bars up to the signal: trend, structure,
    volume, level, relative strength, volatility);
  - market: breadth above-50 and above-200 at that session, IHSG close / its SMA200 - 1, IHSG 20-session return, the
    stock's 60-session return minus IHSG's;
  - sector: the stock's sector rank by the equal-weight 126-session return of its liquid members (round 8's definition;
    0 = strongest, 1 = weakest; missing = 0.5);
  - strategy: one-hot of the six strategy ids.
  Not used, with the reason: foreign flow (history from 2021-11 only); fundamentals flags (not point-in-time, and
  D-092/D-159 make them an aid only, never a filter).
- **Transform.** Numeric features clipped at the training window's 1st/99th percentiles, then standardised with the
  training mean and standard deviation; a missing value is set to the training mean (0 after scaling).
- **Model.** Logistic regression with an L2 penalty (intercept not penalised), fitted by Newton steps in numpy. The
  penalty lambda is chosen inside each training window only, by purged 5-fold cross-validation (embargo 10 sessions)
  on mean log loss, from {0.1, 1, 10, 100, 1000}.
- **Walk-forward.** Test years 2013 to 2026 by signal date. Training set for test year Y: trades whose exit date is
  before 1 January of Y minus a 10-session embargo (purging: a trade whose outcome was not known by then is left out).
- **Take/skip rule.** Take when p >= tau, tau = the 40th percentile of the training window's out-of-fold predictions
  (the inner CV), so about 60% of trades are taken. One rule. A keep-share curve (40% to 100%) is shown, never chosen
  from.
- **Pass rule (pooled walk-forward trades 2013-2026; all must hold):**
  - P1: expectancy(taken) - expectancy(all) >= +0.05R, and the 5th percentile of a block bootstrap of that difference
    (blocks = calendar months of the signal, 2,000 draws) is above 0;
  - P2: win rate(taken) > win rate(all);
  - P3: taken share >= 50% of the trades;
  - P4: total R(taken) >= 0.90 x total R(all) ("return comes first");
  - P5: the expectancy difference is above 0 in at least 2 of 3 periods: 2013-2017, 2018-2021, 2022-2026;
  - P6: expectancy(taken) > expectancy(all) for at least 4 of the 6 strategies;
  - P7: out-of-sample Brier score below the base-rate Brier score (the model knows something at all).
  Calibration (reliability by deciles of p) is reported.
- **If it passes:** the final model is fitted on all closed trades (lambda by the same inner CV, tau by the same rule),
  saved to `config/metalabel/idx.json`, and the live scan adds `meta` (p, take, model version) to IDX rows of the six
  strategies. Gates (`config/risk.yaml → backtest_gates`) are computed per strategy on the walk-forward taken trades and
  shown beside the unfiltered ones. **If it fails:** the module stays (W3 may use it), no model file is wired, and the
  failure is recorded.

## Part 3: managed exits on every strategy (beside the plain version)
Seven exit versions per strategy, fixed now: X0 plain; X1 a third off at +1R and break-even at +1R; X2 half off at +2R
and break-even at +1R; X3 SL+ ladder (+2R locks +1R, +3R locks +2R, +5R locks +3.5R); X4 early take-profit when
RSI(14) > 80 on a close at least +2R in profit; X5 soft time stop at 20 sessions (first close in profit after 20);
X6 a 15% take-profit (Rassam's swing target, memory trade-return-targets). A variant replaces the strategy's own
`manage`/target only in the keys it names.
- Selection on entries 2018-2026 with the round 6 rule: demo(V) >= demo(P); expectancy(V) >= expectancy(P) - 0.05R;
  trades a year(V) >= 0.6 x P's and at least 100; if P passes the clustered tests, V does too.
- Kept variants: one look at 2009-2017 entries; it replaces the parent only if demo >= the parent's and expectancy >=
  the parent's - 0.05R there (round 6 rule), with 2015-2017 shown apart. 42 versions are counted for deflation.

## Part 4: new families (never run on IDX; checked against the research ledgers)
- **N1 Cross-sectional book ranked by a learned score, weekly.** Universe each Friday close: stocks with 260+ sessions
  and a 20-session median traded value >= Rp 1 bn and close >= Rp 50. Features (ranked across stocks to [-0.5, 0.5]
  each date): returns over 5, 20, 60, 120, 252 sessions, close / 250-session high, close / SMA200, close / SMA50,
  ATR(14)%, log(5-session volume / 50-session volume), log traded value, RSI(14), largest daily return of 20 sessions,
  standard deviation of daily returns over 60 sessions. Target: the next 20-session open-to-open return, ranked across
  stocks. Ridge (lambda 10), refitted each January on every earlier weekly cross-section from 2010 whose target window
  ended before that January (purged). Test years 2012-2026, one run. Book B1: hold the top 10 equal weight; each week
  sell what falls below rank 30 and fill free slots from the top. Book B2: B1 but in cash while breadth(50) < 0.40.
  Trades at the next session's open with IDX fees and slippage on every buy and sell. Benchmark: the equal-weight
  eligible universe. **Pass (each book):** net CAGR >= 10% a year, CAGR minus the benchmark's >= 5 points, Sharpe of
  weekly net returns >= 1.0, max drawdown <= 25%, and positive excess in both 2012-2018 and 2019-2026. A passing book
  needs a portfolio runner that does not exist; it would go to the lead, not into a YAML.
- **N2 Earnings-announcement drift (filing dates from www.idx.id).** Events: `GetFinancialReport` (rdf; tw1, tw2,
  tw3, audit; report years 2019-2026), the earliest `File_Modified` per company and period. d1 = the first session
  dated after the filing date (calendar date, so a filing during or after a session waits a day). EAR = close(d1+1) /
  close(d1-1) - 1 minus IHSG's same return. Signal at the close of d1+1 when EAR >= threshold and the 20-session median
  value before d1 is >= Rp 1 bn; enter at the next open (slippage), 3 ATR(14) stop (intrabar, gaps at the open), exit at
  the open after `hold` sessions; IDX fees. Design grid (9 cells): threshold {3%, 5%, 8%} x hold {20, 40, 60}.
  Design = d1 from 2019-07-01 to 2023-12-31; holdout = 2024-01-01 to 2026-11-27, one look at the best design cell.
  **Design pass:** >= 100 trades, expectancy >= +0.15R, profit factor >= 1.3, and mean net return above the control
  (all events below the threshold, same entry and exits). **Holdout pass:** expectancy >= +0.15R and profit factor
  >= 1.3 on >= 50 trades.
- Checked and not run, with the reason: dividend run-up (round 8 scout: +1.6% in 10 sessions, under the swing target);
  index inclusion (no free history; LQ45 additions gain on day one); washout/forced-selling rebounds (2026-11-26 event
  study and the anomalies note: IDX losers keep losing; washout recovery failed out of sample).

## Reporting
Every run writes a report to `vault/40-Backtests/` (failures too) and the round note
`vault/30-Research/2026-12-10 IDX strategies round 12.md`. Win rates beside break-even win rates and trades a year.
