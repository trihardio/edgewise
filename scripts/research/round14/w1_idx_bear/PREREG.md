# Round 14, W1: the IDX bear-regime book: pre-registration

Written 2026-12-11, before any return of any rule below was computed. Read before writing it (no returns): the
round 14 and round 13 BRIEF_COMMON, the vault notes on IDX failures (Why known setups fail, Quant anomalies,
Time-series tests, Four new IDX ideas, round 12, round 13 W3), bar sanity of my panel (`cache/sanity.json`) and
COUNTS of index-level trigger days per bear episode (numbers below). Rules: `../BRIEF_COMMON.md`.

## Data (all free, no login)
- Stocks: today's All IDX listing (`batch.universe_rows("idx_all")`, 838 names, all loaded), Yahoo daily through
  `load_ohlcv(sym, "1d", "2000-01-01", use_cache=False)`, closed bars, split- and dividend-adjusted, 2000-03-30 to
  2026-12-11 (`fetch.py stocks` -> `cache/panel.parquet`). Survivorship: delisted stocks are missing (flatters longs).
- Bar sanity (`sanity.py`): on liquid stock-days the open is a copy of the close on 53% (2000), 23-33% (2001-2005),
  55-70% (2006-2008), 79-98% (2009-2012), 41% (2013), 60% (2014), 10-14% from 2015. So in the 2008 and 2013 design
  bears a "next open" fill is mostly the next session's close. Not fixed; design results are also given by era.
  Flat bars 0.2-1.9%; no zero opens; 16 rows with high < low (dropped where met). Liquid names (>= Rp 5 bn a day) per
  session: 2-8 in 2000-2003, 17-44 in 2004-2008, 37-95 in 2009-2020, 150-220 from 2021.
- IHSG, regime and breadth50: `../regimes_idx.csv` as built by the lead (not changed). Breadth exists from 2008-03-18.
- USD/IDR: ECB reference rates (`fetch.py ecb`, eurofxref-hist.zip), IDR from 2005-04-01. Rate of day t is published
  about 16:00 CET (22:00 WIB), after the IDX close: it gates a decision at t's close for a fill at t+1's open.
- Yahoo `info["industry"]` (today's classification) and dividend history with the not-dividend-adjusted close
  (`fetch.py meta`), for every stock that met Rp 5 bn on any session.

## Shared definitions
- Regime of a decision: daily rules, the label of the signal session t (closes to t). Hourly rules: the label of the
  last session dated before the signal's day (the hourly rule decides inside the day; that is what it could know).
- Periods: design = signal session before 2018-01-01; validation = from 2018-01-01 to the end of data (2026-12-11).
  Bear episodes for the per-episode tables: `../episodes.csv`; bear sessions outside an episode are "other".
- Universe at the signal bar = the live scan: 20-session mean of close x volume >= Rp 5 bn (`config/screener.yaml`
  hunter.liquidity.idx_min_value) plus the batch clean filter (`pumps.filter_rules("idx", 1)`: price >= Rp 5, Rp 1 bn,
  no zero-volume session in 5, no pump). Nominal rupiah on adjusted prices: early years are thinner.
- Costs: buy 0.15%, sell 0.25%, ONE tick a fill by price band (`engine.Costs.from_spec`), lot 100. 2x = fees and
  ticks doubled (`Costs.scaled(2)`).
- Auto-rejection (dated sources): symmetric 30% both sides before 2008-10-13 (detikFinance 2008-10-31: "dari semula
  30% untuk batas atas dan bawah"; assumed back to 2000); 10% both 2008-10-13..2008-10-30; ARA 20% / ARB 10%
  2008-10-31..2009-01-18 (same article); three symmetric tiers 35/25/20% from 2009-01-19 (detikFinance 2009-01-19);
  then round 13 W3's sourced schedule (ARB 10% 2015-08-25, symmetric 2017-01-03, 10% 2020-03-10, 7% 2020-03-13,
  15% 2023-06-05, symmetric 2023-09-04, 15% 2025-04-08, 7% 2026-10-19). Simulator: no buy at an open at the upper
  limit, no sell on a bar locked at the lower limit (W3 rules). Engine trades: the engine does not model limits; a
  trade whose entry bar is locked at the upper limit all day (open = high = low at the limit) is dropped and
  counted; exits on lower-limit-locked bars are counted.
- Trades still open at the end of data are not counted (listed separately).
- Metrics per cell: trades, trades a year, independent entry days, win %, break-even win % (|avg loss| / (avg win +
  |avg loss|)), mean R, mean net %, share >= +3% net, PF (on R), day-clustered bootstrap 5th percentile of mean R
  (2,000 draws), mean R without the best 5% of symbols, mean R at 2x costs.

## Task 2: regime table of the existing IDX rules (no tuning, no variants)
- Daily, official engine (`engine.run` on `batch.stock_spec(spec, "swing", ...)`, as round 6/12 batches run them,
  plus the live Rp 5 bn floor as an entry rule), every stock of the panel, 2000-2026: `idx-52w-high-hold-v10`,
  `idx-52w-high-hold-alt-v4` (forward-testing), `idx-calm-uptrend-v5`, `idx-elliott-wave3-swing-v11`,
  `idx-near-high-squeeze-release-momentum`, `idx-turtle-breakout-sweep`, `idx-foreign-accumulation` (foreign data
  from 2021-11-23 only) (backtesting). Signal session = bar before the fill; for buy-stop specs the earliest bar of
  the `within_bars` sessions before the fill whose entry was true (round 12's rule).
- Hourly: the 8 `idx-intraday-*-v3`: the round 13 W1 engine trades are reused, not rerun
  (`data/results/research/idx_round13/w1_replay/trades_replay.pkl` = Kaggle 2020-04..2023-01, never tuned on;
  `trades_design.pkl` = app cache 2024-12..2026-11, tuned on), universe A (the live top 60), 1x and 2x, with W1's
  drops (split-like jump in the trade, entry locked at the upper limit).
- Cells: regime {bull, mixed, bear} x period {design, validation} (hourly: window {Kaggle, app cache}) x cost {1x, 2x}.
- Decision rule per rule and regime (fixed here):
  - ON (full size): pooled trades in that regime >= 30; pooled mean R > 0 at 2x costs; day-clustered p5 > 0 at 1x;
    and mean R > 0 at 1x in both periods (hourly: both windows) with >= 10 trades each.
  - REDUCED (quarter size, paper only): pooled mean R > 0 at 1x and the validation period (hourly: the Kaggle window)
    mean R > 0 at 1x, but ON fails.
  - OFF: everything else, including fewer than 10 trades in the regime (no evidence; the baseline is cash).

## Task 3: new long-only bear-regime rules: 5 families, 16 versions
Common to the simulator families (F1, F2, F4, F5): signal at IHSG's closed session t; buy at t+1's open + 1 tick;
stop = fill - 2.5 x ATR(14) at t (intrabar, gap fills at the open, catastrophe stop and the R unit); time exit at the
open H sessions after the entry session; limits as above; one position per stock per version (a stock already held
is skipped); a trade whose exit falls after 2026-12-11 is not taken. Simulator = round 13 W3's (copied into
`sim.py`, limit schedule extended back to 2000), reconciled again against `engine.run` on W3's `recon_spec.yaml`
before any family runs.

**F1 CAP: bear capitulation basket. Regime-filtered child of two failed families, said so:** round 13 W3 F1 "market
washout rebound" (IHSG drop day, top 20 liquid, hold 3-5: no cell positive in both windows, best pooled +0.018R) and
round 1 idea 2 "washout recovery" (breadth turning up from below 20%, momentum stocks, up to 60 sessions: OOS
-2.93%, n = 72). Changes: bear regime only; the trigger is the market state (breadth50 <= B) plus the first up close
of IHSG, not the drop day; the basket is the top 20 eligible by 20-session value (index leaders, not momentum
names); holds of 10-20 sessions, not 3-5. Why in an IDX bear: forced selling (margin calls, fund redemptions,
foreign outflows) hits the liquid leaders because thin stocks lock at the lower limit; when breadth has collapsed and
the index closes up, the forced supply is spent; the parent's 3-5 session holds paid the ~1% round trip on a move
that needs weeks. Trigger: regime(t) = bear, breadth50(t) <= B, IHSG close(t) > close(t-1), none in the 10 sessions
before. Versions (4): CAP-B25-H10, CAP-B25-H20, CAP-B30-H10, CAP-B30-H20. Event days counted: B25 30 (11 design,
19 validation), B30 49 (17, 32). (B <= 0.20 left 7 design days, too few: not run.)

**F2 THR: breadth thrust inside a bear (bear-market rally continuation).** Why: IDX longs pay when more than half of
stocks are above their 50-day average (vault: Why known setups fail); a jump from a washed-out market to broad
participation in 10 sessions (a Zweig-type thrust) is the earliest bear-regime moment that condition returns, and
short covering / foreign return tends to continue for weeks. Trigger: regime(t) = bear, breadth50(t) >= 0.40 and
breadth50(t) - min(breadth50 over t-10..t-1) >= 0.25, none in the 20 sessions before. Basket: top 20 eligible by
value. Versions (2): THR-H20, THR-H40. Event days counted: 8 (4 design, 4 validation). **Declared underpowered:**
it cannot meet the event-day minimum below, so it is descriptive and cannot pass.

**F3 RSL: relative-strength leaders in a bear, pullback reclaim (official engine, DSL).** Relatives: Calm Uptrend v5
(crosses back above its 20-day with a 12-month gain, any regime), round 1 idea 3 "strong sector in a weak market"
(failed in sample, -1.69%), and the measured "strong stock + breadth < 40%" breakouts (OOS -8.6% / -5.1% at 20/60
sessions). Why it could still work: a stock holding a rising 200-day average while IHSG is in a bear has its own
buyer (earnings, sector, a controlling holder); buying its reclaim of the 20-day after a pullback, not a breakout,
avoids the extended entries that lost. Spec (`specs/rsl-*.yaml`): long rules `regime("idx") < 0`, `close > ma200`,
`ma200 > prev(ma200, 20)`, `roc(close, 120) > M`, `crosses_above(close, ma20)`, plus the universe rules; stop 3 x
ATR(14); exit when close < ma50; time stop 40. Versions (4): M in {10, 30} x entry {E1 next open, E2 buy stop one
tick above the signal high, live 2 sessions}. Candidate signals counted (approximate, before the engine): M10 1,456
stock-days (198 design), M30 839 (78 design).

**F4 FX: rupiah-weakness exporters.** Why: coal, metal and gold miners, oil and gas producers and pulp makers earn
US dollars and pay costs in rupiah; IDX bears coincide with foreign outflows and a falling rupiah (2008, 2013, 2015,
2018, 2020, 2026); a weaker rupiah lifts their rupiah earnings while the rest of the market falls. Basket: eligible
stocks whose Yahoo industry is one of Thermal Coal, Coking Coal, Gold, Other Precious Metals & Mining, Other
Industrial Metals & Mining, Copper, Aluminum, Silver, Oil & Gas E&P, Paper & Paper Products (Farm Products left out:
it mixes palm-oil exporters with domestic poultry); the top 10 of them by 20-session value. Trigger: regime(t) =
bear and T1: USD/IDR(t) / USD/IDR(t-20 sessions) - 1 >= 2%, or T2: USD/IDR(t) at its highest of the last 60
sessions (ECB rate forward-filled to IDX sessions); none in the 10 sessions before. Versions (4): FX-T1-H10,
FX-T1-H20, FX-T2-H10, FX-T2-H20. Event days counted: T1 51 (25 design, 26 validation), T2 41 (19, 22).

**F5 DIV: defensive dividend payers in a bear.** Why: in a falling market, income holders (pension and state funds)
keep high-yield, low-beta names and their dividends are a return the index does not pay. Book: on every 20th
session (session number divisible by 20) with regime(t) = bear, buy the eligible stocks with trailing-12-month
dividend yield >= 4% (dividends with ex-date in (t - 365 days, t], over the not-dividend-adjusted close of t), the 10
highest yields; hold 20 sessions (H = 20). Versions (2): DIV-Y (yield only), DIV-YB (also 120-session beta to IHSG
< 0.8). Adjusted prices carry the dividend into the return.

Versions in total: 4 + 2 + 4 + 4 + 2 = **16** (cap 40). Each family is also reported in bull and mixed regimes
with the same trigger (regime clause dropped), descriptive only.

## Controls (round 13 method item 6)
- Basket families: (a) in-regime random days: as many bear sessions as the rule has event days, drawn at random
  from the bear sessions of the same period (breadth-carrying sessions for F1/F2, ECB-carrying for F4), the same
  basket rule and exits, 50 draws; (b) same event days, the same number of random eligible stocks from outside the
  rule's basket, same exits, 50 draws. F5: (a) the 10 most liquid eligible stocks on the same rebalance days (the
  index leaders), (b) 10 random eligible stocks on the same days, 50 draws.
- F3: (a) random bear-regime bars of the same stock (as many as it signalled), same engine exits; (b) the same
  signal day on a random other eligible stock that did not signal, same engine exits. Draws: 5 (engine cost).
- "Beats a control" = mean R above the control's mean R (mean over draws), at 1x.

## Pass rule (BRIEF_COMMON, plus stricter items marked *)
- Design (bear, before 2018): >= 30 trades; *basket families also >= 8 independent event days; mean R > 0 and
  day-clustered p5 > 0; PF >= 1.2; mean R > 0 at 2x; beats both controls.
- Validation (bear, 2018 to 2026-12-11): >= 30 trades; *basket families also >= 8 event days; mean R > 0; > 0 at
  2x; PF >= 1.1; > 0 without the best 5% of symbols; beats the in-regime random control (a); positive in at least
  half of the validation episodes it traded in.
- Finalists: at most 3, only versions that pass both; if more pass, the highest validation mean R at 2x. No
  historical holdout is spent (round 14 rule C). A finalist goes to the lead for an unpassed paper test at 0.25%
  risk, stopped at -5R or 30 trades below 0R, promoted at 30+ trades averaging +0.15R.
- Targets reported, never forced: win rate > 60% (with break-even), planned reward:risk >= 2 (time exits: none),
  mean net >= 3% a trade.

## Task 4: baseline
For every finalist, and if none passes for the best version of each family by validation mean R (labelled "not
passed"): the demo account (`batch.demo_account`, Rp 100 m, 1% risk, `config/risk.yaml` limits) per bear episode,
started fresh at the episode's first session with the trades signalled inside it, against cash (0%) and IHSG held
from the episode's first close to its last.

## Deviations
Logged below with the reason, never made silently.

1. (Clarification, before results.) The simulator also refuses a STOP sell on a bar locked at the lower limit all
   day (high = low = close at the limit) and sells at the next possible open instead; W3's copy filled the stop
   there. More conservative; the reconcile (limits off) is unaffected (out/reconcile.json: 2,099 trades matched,
   |dR| = 0).
2. (Addition, task 4.) The demo table also shows the bear-signalled trades of the two forward-testing rules (52-Week
   v10, Alt v4) beside the new books, for reference.
3. (Report format.) The per-cell by-year tables of round 13 item 8 are replaced by per-bear-episode tables: the
   episodes are this round's unit, and a by-year split of bear trades repeats them.
4. (Reading of task 4.) "Best version of each family by validation mean R" took the mean R at 1x.
