---
type: research
date: 2026-12-05
markets: [idx, crypto]
status: done
tags: [research, round-8, idx, crypto]
---

# Strategies round 8: new sources and structure (2026-12-05)

Rassam's ask after round 7: new knowledge (nothing already measured), valid patterns and confluence, a real
improvement for the forward test, high reward:risk, small stops, better entries. Round 7 is in
[[2026-12-05 IDX strategies round 7, trade anatomy]]; the decisions are D-161 and D-162.

## Protocol (fixed before any run)

- **Windows.** IDX design = entries 2018-01-01 to 2026-11-27. IDX holdout = entries before 2018-01-01, read on
  2015-2017 only (Yahoo's IDX open equals the close before 2015). Crypto design = before 2024-07-01, holdout from
  2024-07-01.
- **Who looks.** Builders work on design data only. Each builder leaves a `holdout_look.py` that refuses to run
  without `--i-am-the-main-session`; the main session runs it once per frozen version.
- **Design rule, IDX.** Median account return over 200 reorderings of same-day entries (seed 7) at or above the
  parent's 75th percentile; median drawdown at most 1.25 x the parent's; at least 100 design trades; expectancy at
  least +0.15R; profit factor at least 1.3; the "carried by a few stocks" tests pass when the parent's do; still ahead
  of the parent without 2021 and 2025.
- **Holdout rule, IDX.** 2015-2017 entries: at least 30 trades, median account return at or above the parent's,
  median drawdown at most 1.25 x the parent's. One look. A fail is final for that version.
- **Free data only.** A source that refuses a plain script is replaced, never retried with a fake browser.
- **Brief every agent read:** kept in the session scratchpad (`r8_brief.md`); its rules are the bullets above plus
  the list of results already known.

## 1. Sector-momentum gate (idea I1 of [[2026-11-28 New strategy research]])

Scripts: `scripts/research/round8/sector-gate/`. Results: `data/results/research/round8/sector-gate/`.

**Hypothesis as fixed.** A trend entry is taken only when the stock's IDX-IC sector is in the top 3 (S3) or top 5 (S5)
of 11 by 126-session return (equal-weight mean of liquid members, known at the close before the entry).

**Causality.** The sector table rebuilt on bars cut at three design dates matches on every row up to each cut
(0 differing cells). A centred liquidity window (a planted leak) gives 105 differing rank cells, so the test catches a
leak.

**Root test (no strategy, month-ends 2018-2026, no costs).** Top minus bottom sector tercile, next 20 sessions:
+1.19% (95% interval +0.29 to +2.20), positive in 7 of 9 years. Next 60 sessions: +2.67% (+1.01 to +4.44).
Inside terciles of the stock's own return the gap stays at +1.17%.

**Design results** (median account return over 200 reorderings; parent's 75th percentile in brackets):

| Parent | Parent | S3 | S5 |
|---|---|---|---|
| 52-Week High Hold v8 | +377% (+412) | 289 trades, +0.59R, +242%: no | 457, +0.53R, +137%: no |
| 52-Week High Hold Alt v3 | +152% (+172) | 210 trades, +1.27R, +542%, drawdown 9.1% vs 17.4%: **kept** | 343, +1.12R, +266%: kept |
| Calm Uptrend v4 | +299% (+372) | 287, +0.44R, +155%: no | 445, +0.55R, +260%: no |
| Elliott W3 v11 | +624% (+696) | 181, +1.47R, +718%: no (behind without 2021 and 2025) | 278, +1.10R, +564%: no |
| Foreign Accumulation | +16% (+29) | 452, +0.12R, +19%: no | 727, +0.13R, +6%: no |
| Squeeze Release | +106% (+122) | 159, +0.67R, +84%: no | 248, +0.47R, +36%: no |
| Turtle After Sweep | +68% (+81) | 347, +0.42R, +81%: no (behind without 2021 and 2025) | 515, +0.38R, +48%: no |

The hypothesis "the gate helps every trend strategy" fails: it passes on one parent of seven.

**Attacks on Alt v3 S3 (23.6 trades a year, win rate 37.6%, 187 entry days, ahead of the parent in 7 of 9 years).**
- A gate on the stock's own 126-session return gives +144%, below the parent: the lift is not own momentum alone.
- One JARR trade is 94R of 266R. Without it: +261%, still above the parent's 75th percentile.
- 2.2% of random 210-trade subsets of the parent match S3. For S5 it is 14%, so S5 is close to "fewer trades".
- Stocks listed after mid-2017 carry 69% of S3's R. Trades that pass only because of young sector members earn
  +2.36R; trades that pass on older members alone earn +0.84R, about the parent's. Stocks missing from today's list
  are 8.6% of liquid stock-days in 2022, so survivorship can inflate exactly the young-member part.
- IDX-IC started on 25 January 2021 (IDX announcement, reported by S&P Global and Kontan). Labels before that date
  are today's labels read backwards. This covers all of 2015-2017.

**Holdout reading, fixed here before the look.** One look, Alt v3 S3 only, rule as in the protocol. S5 gets no look.
Because of the sector labels and survivorship above, an adoption from this look is at most "forward test beside the
parent", never a replacement.

**Holdout look (taken once, 2026-12-05, `holdout_look.py idx-52w-high-hold-alt-v3:S3`).**

| 2015-2017 entries | Trades | Win rate | Expectancy | Median account return | Median drawdown |
|---|---|---|---|---|---|
| Alt v3 (parent) | 125 | 36.0% | +0.159R | +14.4% | 7.9% |
| Alt v3 with S3 | 62 | 29.0% | +0.037R | +4.8% | 5.5% |

**Not adopted.** The gate cuts the account return to a third and the expectancy to near zero on the years it did not
see. 2009-2017 (shown, not used): +43.7% against +46.5%. This is the second rule that tripled Alt v3 on 2018-2026
and failed 2015-2017 (the first was the confirmed-trades rule, D-162): Alt v3's design years reward any rule that
concentrates it on the 2021 and 2025 leaders, and the builder's young-listing finding says the same.

## 2. IDX cross-asset drivers (scout only, design dates 2018 on; nothing built)

Scripts: `scripts/research/round8/scout-idx-crossasset/`. Outputs: `data/results/research/round8/scout-idx-crossasset/`
(`lead_lag_design.json`, `overnight_split.json`). About 150 figures read, none tuned.

- **Closed, no effect found:** the US overnight move (it is in the opening gap: correlation 0.15-0.37 with the gap,
  about 0 with the session), EIDO beyond the S&P, USD/IDR, the US 10-year yield, the dollar index, nickel, Brent,
  Australian coal miners (WHC, NHC), lagged monthly IMF commodity prices. Bank Indonesia decision dates are free but
  too few.
- **Coal-trend gate on coal stocks (idea I3):** coal above its 200-day average: coal-stock basket +1.46% a week
  against -0.08%. Not built: the only free daily coal series (Yahoo `MTF=F`, Rotterdam API2) has no bar after
  2025-12-26, so the gate cannot run in the forward test, and 29 of 34 gated entries fall in 2020-2022. No free
  Newcastle series exists. Palm oil shows the opposite sign; gold's gate is on 35 of 40 days.
- **Commodity breaks out before the stocks:** 10-16 coal events from 2-3 episodes; 4 of 6 commodity-stock pairs
  disagree. Too few independent events.
- **Blocked sources, not retried:** stooq, investing.com, CME, barchart.
- **Free series checked (Yahoo, FRED):** `MTF=F` coal (dead), `NICK.L` nickel, `CPO=F` palm oil (settlement only, a
  217-day gap in 2016-17, every move above 8% is a roll at a month start), `ZL=F`, `GC=F`, `BZ=F`, `IDR=X`; tin and
  pulp have no free daily price; Yahoo has no IDX sector indices.

## 3. IDX events and calendar (scout only, 2018 on; nothing built)

Scripts: `scripts/research/round8/scout-idx-events/`. Outputs: `data/results/research/round8/scout-idx-events/`.
About 30 cuts, descriptive, before costs.

- **Dividend run-up before the cum date (idea I5).** Yahoo dividends (`actions=True`): 3,019 dividends, 511 stocks,
  2018-2026; the raw close fell on the ex-date in 72%. With a rule that needs no future data (cum date predicted as
  last year's plus 364 days, stable payers, prior-year yield 4% or more, 187 events): mean excess over the all-stock
  mean +1.6% in 10 sessions, +2.3% in 20; medians +0.5% and +1.6%. With the real date and yield known (lookahead,
  2,391 events): +2.6% mean. About 27 events a year in 7 seasons, clustered April to July. Real but far below the
  10% swing target, so not built. The yield-band cells were read after the fact.
- **New listings, first year.** Entry at session 20, held 120 sessions, 381 listings: median -13.9%, mean 0.0%, 28%
  reach +10%. No conditional edge measured. IDX listing dates (`www.idx.id/primary/StockData/GetSecuritiesStock`)
  match Yahoo's first bar exactly on 368 of 385.
- **Dropped:** MSCI additions (no free history; Indonesian additions frozen), LQ45 additions (gain is on the first
  day, 3-6 a year), ex-date hold (+0.85% median before tax and costs), splits (no announcement dates), ARA hits,
  earnings drift (dates for large caps only), Ramadan, buybacks, lock-up expiry.
- **Access:** `idx.co.id` and `e-ipo.co.id` refuse scripts (not retried). `www.idx.id` works; `GetCalendar` reaches
  back to 2024-01, `GetStockSummary` to 2020-06.
- **Source check owed:** the scout could not find the vault's "190 IPOs, median 1-year -22.5%" figure in the
  abstract of the 2025 Global Business Review paper it is cited to. Unverified until the full text is read.

## 4. Listing Decay Short on listings it cannot see today (Binance perp-first, Bybit)

Scripts: `scripts/research/round8/listing-coverage/`. Results: `data/results/research/round8/listing-coverage/`
(`design_results.json`, `trades_*.csv`). The rule is the frozen [[Crypto Listing Decay Short]] of round 7 (D-152),
nothing varied: 9 group cuts, 2 controls. Only the listing date changes per group.

**Reproduction.** The round 7 panel rebuilt with a maximum difference of 0; the engine gives round 7's validation
figures (120 trades, +0.246R, 63.3% wins); the builder's harness matches the engine on all 194 design trades.

**Design (listings before 2024-07-01; R net with real funding, flat funding in brackets):**

| Group | Trades / coins / entry days | Win | R | 2x costs | PF | Years positive | Without best 3 coins | Same day on an old Binance coin (rule beats) |
|---|---|---|---|---|---|---|---|---|
| Binance, spot first | 46 / 27 / 45 | 58.7% | +0.139 (+0.117) | +0.043 | 1.34 | 3 of 5 | -0.005 | -0.018 (93.5%) |
| Binance, perp first | 169 / 86 / 134 | 60.4% | +0.240 (+0.191) | +0.176 | 1.61 | 5 of 5 | +0.190 | -0.045 (100%) |
| of which perp only (no spot by day 3) | 42 / 18 / 37 | 50.0% | -0.024 | -0.068 | 0.95 | | | |
| of which spot within 3 days | 127 | | +0.327 | | | | | |
| Bybit, new (not on Binance 3 days before) | 286 / 157 / 207 | 60.5% | +0.219 (+0.189) | +0.146 | 1.58 | 4 of 4 | +0.189 | +0.096 (99%) |
| of which Bybit 4+ days before Binance, or never | 198 | | +0.256 | | 1.74 | | | |
| of which never on Binance | 146 | | +0.300 | | | | | |
| of which listed with Binance (3 days either side) | 88 | | +0.135 | | 1.29 | | | |
| Bybit, coin already on Binance (placebo) | 454 / 232 / 273 | 54.2% | +0.086 (+0.047) | -0.002 | 1.19 | 3 of 5 | | (78%) |

- **Binance perp-only coins:** 42 trades, negative. Too few; the reason the rule cannot fire today (no spot bar) is
  not fixed by counting age from the perp's first day on this evidence. 75% of the perp-first group are coins with a
  spot pair within 3 days, which the live rule already trades and round 7 already held out.
- **Bybit new listings:** the one new group that passes. Caveats from the builder: 141 of 286 trades fall in 2024 H1;
  old coins shorted on the same days also earned +0.096R, so part of the gain is the market's direction; 20 trades
  open at the cut are marked at the last close (without them +0.198R); Bybit funding hits its 3% cap on some
  settlements (mean per trade -0.45% of notional, median +0.26%).
- **Data problems found:** Binance `onboardDate` is reset on 9 relaunched perps; `DOTECO` is an index perp (dropped);
  `LUNA2` and `DODOX` are the `LUNA` and `DODO` spot coins; 4 Bybit perps carry a placeholder launch date of
  2018-01-01; 51 flat zero-volume Bybit bars in 2022 (dropped).

**Holdout reading, fixed here before the look** (`holdout_look.py`, sha256 `fe3512b9...`, decisions 2024-07-01 to
2026-11-27, one look, logged before data is read). Only the **Bybit new** group is judged; the other rows are shown.
It passes only if all of these hold:
1. at least 100 trades;
2. R with real funding above 0, and above 0 at 2x costs;
3. profit factor at least 1.3;
4. above 0 without the best 3 coins;
5. positive in at least 2 of the 3 calendar parts (2024 H2, 2025, 2026);
6. it beats at least 90% of the same-day draws on old Binance coins (otherwise it is "alts fell", not listings).
A pass means: `listing_age()` learns Bybit launch dates and the forward bot may take the rule on Bybit new listings
at its normal size. A fail is final. Binance perp-only gets no adoption either way.

## 5. Entry structure pack (from the entries scout)

Scripts: `scripts/research/round8/entry-pack/` (`pack.py`, `tick_stress.py`, `specs/`). Results:
`data/results/research/round8/entry-pack/` (`judge.txt`, `tick_stress.txt`, `by_year_exp.txt`, `all/`, `extra/`).

**Scout finding behind it** (`scripts/research/round8/scout-entries/descriptive_check.py`): on v8 the signal bar's low
is a median 1.81 ATR below the entry and 85% of winners never trade below it in their first 5 sessions.

**The five changes, fixed before the runs** (35 versions on 7 parents):
- **E1** failed-breakout exit: a close below the signal bar's low minus 0.1 ATR(14) within 10 sessions sells at the
  next open.
- **E2** buy-stop entry: instead of the next open, a buy order one tick above the signal bar's high, live for 2
  sessions; no fill, no trade.
- **E3** quiet-breakout gate: signal-day volume at or below its prior 5-session average. **E3b** is the opposite.
- **E12** = E1 and E2 together.

**Engine proof.** E1 and E2 run on a research copy of the engine loop (`src/` untouched). With both off it reproduces
every parent design trade exactly (v8 806 of 806, Alt v3 662, Calm v4 782, Elliott 501, Foreign 1,509, Squeeze 466,
Turtle 868; largest R difference 0). A separate check of the E1 and E2 rules against the bars finds 0 violations and
does flag the parents' trades, so it can fail.

**Design results** (median account return over 200 reorderings; parent's 25th-75th in brackets):

| Parent | Parent | E1 | E2 | E3 | E3b | E12 |
|---|---|---|---|---|---|---|
| 52-Week High Hold v8 | +377% [328, 412], dd 16.3% | +294%: no | **+453%, dd 10.8%, 602 trades, win 37.0%, +0.637R: kept** | +22% (99 trades): no | +411%: no | +387%: no |
| 52-Week High Hold Alt v3 | +152% [134, 172], dd 17.4% | +197%: kept | **+378%, dd 14.3%, 483 trades, win 36.4%, +0.980R: kept** | 29 trades: no | +173%: kept by 1 point | +271%: kept |
| Calm Uptrend v4 | +276% [240, 366], dd 13.9% | +246%: no | **+422%, dd 12.8%, 514 trades, win 24.9%, +0.571R: kept** | +143%: no | +198%: no | +386%: kept |
| Elliott W3 v11 | +624% [568, 696], dd 10.4% | +752%: kept | +342%: no | 74 trades: no | +489%: no | +268%: no |
| Foreign Accumulation | +16% [5, 29] | +9%: no | +21%: no | +4%: no | +7%: no | +20%: no |
| Squeeze Release | +106% [95, 122] | +77%: no | +54%: no | +32%: no | +60%: no | +30%: no |
| Turtle After Sweep | +68% [54, 81], dd 13.1% | +64%: no | **+83%, 641 trades, win 40.9%, +0.450R: kept** | 91 trades: no | +61%: no | +75%: no |

**Family effect** (parents with a higher median account; mean change in win rate / drawdown): E1 2 of 7 (-3.1 / -0.4
points), **E2 5 of 7 (+1.9 / -2.3)**, E3 0 of 7, E3b 2 of 7, E12 5 of 7 (0.0 / -2.1). Both volume halves mostly fail:
breakout-day volume carries no consistent information here. Quiet breakouts win more often on 5 of 7 and win less.

**Attacks on E2.**
- Touch fills (the high reached the order by at most one tick): 44-226 a run. Without them v8, Alt v3 and Turtle
  still pass; Calm v4 misses on trade count only.
- Gap fills (the open is already above the order) are 15-36% of fills and do worse than other fills on 5 of 7.
- One extra tick paid on every fill (`tick_stress.txt`, approximate): only Alt v3 E2 and E12 still pass. v8 E2 falls
  to +400% against the parent's 75th percentile of +412%; Calm v4 and Turtle fail.
- v8 E2 is worse than the parent in the losing years 2019 and 2026, and much of its gain is 2018.
- Not checked: whether a broker's buy-on-break order fills like this, queue depth, tick sizes on split-adjusted
  prices.

**Holdout reading, fixed here before the looks** (`holdout_look.py`, sha256 `9bc80d48...`, 2015-2017 entries, the
protocol's rule). Looked at: E2 on the four parents that kept it on design (v8, Alt v3, Calm v4, Turtle), one look
each. E1, E3b and E12 get no look (no family effect, a 1-point pass, and trailing E2). Because four looks give four
chances, a parent adopts E2 only if its own look passes **and** at least 2 of the 4 looks pass. Alt v3 has now failed
two holdouts after tripling on design (D-162 and section 1), so its design figure counts for nothing here.

**Holdout looks (one each, 2026-12-05, 2015-2017 entries, medians of 200 reorderings):**

| Parent | Trades (parent / E2) | Win rate | Expectancy | Median account return | Median drawdown (limit) | Verdict |
|---|---|---|---|---|---|---|
| 52-Week High Hold v8 | 139 / 95 | 36.7% / **47.4%** | +0.233R / **+0.425R** | +13.0% / **+26.2%** | 6.5% / 8.0% (8.1%) | pass, drawdown at the edge |
| 52-Week High Hold Alt v3 | 125 / 86 | 36.0% / **45.3%** | +0.159R / **+0.321R** | +14.4% / **+23.5%** | 7.9% / 7.2% (9.9%) | pass |
| Calm Uptrend v4 | 159 / 113 | 23.9% / **30.1%** | +0.169R / **+0.321R** | +29.0% / **+38.5%** | 5.3% / 3.3% (6.6%) | pass |
| Turtle After Sweep | 111 / 80 | 36.9% / 43.8% | +0.299R / +0.370R | +9.6% / +7.0% | 4.7% / 3.8% (5.9%) | fail (account) |

3 of 4 looks pass, so the family condition holds. On all four the win rate rises 6 to 11 points and the expectancy
rises; Turtle fails because it takes fewer trades for a lower account return. Without touch-only fills (shown, not
used) the win rates are 51.3%, 47.1%, 36.6% and 50.8%: the fills that barely reach the order are the weak ones, and a
real order takes them. v8's E2 account does not move across reorderings because only 7 of its entry days in 2015-2017
hold more than one fill.

**Adopted as new versions** (`entry: {stop: {within_bars: 2}}`, a new engine entry type, `docs/strategy-dsl.md`):
`strategies/idx-52w-high-hold-v10.yaml` (v8 + E2), `idx-52w-high-hold-alt-v4.yaml` (Alt v3 + E2),
`idx-calm-uptrend-v5.yaml` (Calm v4 + E2). Status `backtesting`; which version runs in the forward test is Rassam's
call. The real engine reproduces the research copy's E2 trades exactly on all three (967, 805 and 892 trades, largest
entry and R difference 0: `scripts/research/round8/entry-pack/verify_engine.py`).

**What is still open on E2.** One extra tick on every fill removed the design pass on v8 and Calm v4, and this was
not rerun on the holdout (a second look). The paper broker and the live scan do not place buy stops for a strategy
yet, so a forward test of these versions needs that wiring first.

## 6. Which same-day signal to take, and several strategies on one account (nothing kept)

Script: `scripts/research/round8/signal-ranking/rank.py` (`test | lever | keys | attack | sets`). Outputs:
`data/results/research/round8/signal-ranking/`. Design trades only; about 36,000 account runs.

**How much the order can matter.** The account takes 25% to 66% of each strategy's signals; nearly every skip is the
5% open-risk cap (v8: 334 of 359 skips), none the position cap. Random order spreads v8's account from +293% (5th
percentile) to +479% (95th), median +377%.

| Parent | Trades | Days with more than one signal | Taken | Random order: 5th / median / 95th |
|---|---|---|---|---|
| 52-Week High Hold v8 | 806 | 24% | 55.5% | +293 / +377 / +479 |
| Alt v3 | 662 | 22% | 55.6% | +111 / +152 / +207 |
| Calm v4 | 783 | 24% | 66.0% | +202 / +299 / +425 |
| Elliott v11 | 501 | 22% | 57.7% | +522 / +624 / +793 |
| Foreign Accumulation | 1,509 | 80% | 25.1% | -8 / +16 / +56 |
| Squeeze Release | 466 | 38% | 44.8% | +81 / +106 / +141 |
| Turtle After Sweep | 868 | 54% | 31.2% | +37 / +68 / +103 |

**Ranking keys** (126-session return, signal-day volume ratio, ATR%, traded value, closeness to the 252-session
high, each with its reverse as a control): 0 of 70 orderings kept. One reached the 95th percentile (Calm v4, less
liquid first, +491%) and failed the year test (5 of 9); its effect is per trade, not through account slots, and it
falls under the 95th percentile without its top 5 stocks. 200 placebo keys a parent are kept 1.5% of the time, so one
single-parent pass in 70 tries would have been luck about 65% of the time.

**Several strategies on one account** (no second position in a held stock; same-day order random):

| Set | Median | Best single member | Median drawdown, set / best | Kept |
|---|---|---|---|---|
| v8 + Alt v3 | +118% | v8 +377% | 24.0% / 16.3% | no |
| v8 + Alt v3 + Calm v4 | +349% | v8 +377% | 14.8% / 16.3% | no |
| All seven | +405% | Elliott v11 +624% | 15.5% / 10.4% | no |

v8 and Alt v3 are two exits on the same entries (422 of v8's 806 entries have an Alt v3 entry on the same stock and
day), so pairing them hands half of those to the weaker exit. Monthly account correlation: v8 with Calm v4 -0.01,
v8 with Alt v3 0.31. Shown only: v8 alone at 1.37% risk a trade matches the first set's average open risk and gives
+586% with a 21.9% drawdown, so "more capital in use" is what a set mostly buys.

Not checked: combined keys; a rule that prefers the better strategy on a shared stock; the same-cluster limit and
the daily-loss stop, which the demo account does not model.

## 7. Crypto: shorting into token-unlock cliffs (fails the root test; nothing held out)

Scripts: `scripts/research/round8/unlock-cliffs/`. Outputs: `data/results/research/round8/unlock-cliffs/`
(`data_check.txt`, `root_test.txt`, `attacks.txt`, `pit_git.txt`, `pit_sample10.tsv`). Source: the free DefiLlama
emissions files (`defillama-datasets.llama.fi/emissions/<slug>`; the official API asks for payment), snapshot in
`data/cache/defillama_emissions/`. Design only: latest unlock 2024-06-26, latest exit 2024-06-28.

**Hypothesis as fixed.** Short a coin's Binance perp 14 or 7 days before a cliff unlock of at least 2% or 5% of the
already-unlocked supply, cover the day after or 14 days after: 8 cells. Costs 0.4% a round trip and real funding.
Controls: (a) the same coin shorted over the same length on other days, (b) an equal-weight short of all alt perps.

| Cell | Events / coins | Net mean | Excess over (a) | Excess over (b) |
|---|---|---|---|---|
| 2%, T-14 to T+1 | 177 / 39 | -2.26% (median +2.83%) | -5.53% | +0.92% |
| 2%, T-14 to T+14 | 174 / 39 | -9.52% | -12.90% | -0.93% |
| 2%, T-7 to T+1 | 178 / 39 | -0.34% | -2.73% | +1.13% |
| 2%, T-7 to T+14 | 175 / 39 | -7.17% | -9.83% | -0.88% |
| 5%, T-14 to T+1 | 85 / 32 | -4.67% | -9.57% | -1.27% |
| 5%, T-14 to T+14 | 84 / 32 | -12.90% | -20.12% | -1.15% |
| 5%, T-7 to T+1 | 85 / 32 | -1.98% | -4.79% | +0.37% |
| 5%, T-7 to T+14 | 84 / 32 | -8.99% | -14.35% | +1.13% |

- **No cell passes.** 51-60% of the shorts win, and squeezes wreck the mean (ALPHA January 2021 -373%, APT January
  2023 -243%, BIGTIME November 2023 -233%). Funding paid the shorts +0.84% on average. Insider and private-sale
  cliffs are no worse for the price than other cliffs. The best of 8 cells by luck alone would show about +2.2%.
- **The schedule file is today's copy.** DefiLlama's adapter history starts 2023-01-27, so no 2020-2022 schedule
  was on it before the trade; every adapter was edited after the entry (median 4 edits). Of 10 sampled events
  checked against archived pages dated before the entry: 2 verified, 1 partly, 2 are not real cliffs (a continuous
  distribution modelled as steps), 5 could not be verified.
- **Mapping:** 77 protocols checked by hand against Binance perps (prices agree within 0.99-1.004). The existing
  coin filter drops `W` (one letter) and `JUP` (it matches the leveraged-token pattern): a bug to fix in the perp
  list, with no effect here.
- After-the-fact leads on one control only (coins listed 180+ days; events whose schedule DefiLlama already had):
  subsets, not passes.

## 8. Crypto scout: other non-price sources (nothing built)

Scripts: `scripts/research/round8/scout-crypto/`. Outputs: `data/results/research/round8/scout-crypto/`.
- **Funding carry (long spot, short perp):** Binance funding annualised, BTC: 2020 17.2%, 2021 30.6%, 2022 4.2%,
  2023 7.9%, 2024 H1 15.8%; alts -36% to +48% by year. It is a low-return hedge, not a trade with a stop and a
  target, and the paper broker has no two-leg position with real funding. Not built.
- **Binance against Bybit funding spread:** signed spread -2.2% a year on BTC. Nothing.
- **Deribit DVOL** (free, daily from 2021-03-24) and **Binance open interest / top-trader ratios:** no evidence
  found that links them to alt returns.
- **No free history:** ETF flows (Farside refuses scripts after one read), liquidations (Binance's archive has no
  symbols), CryptoRank, Tokenomist, Deribit skew; Binance `openInterestHist` covers 30 days.

**Official batches** (All IDX, junk filter on, swing, 2009-01-01 to 2026-11-28, out-of-sample = the last 30% of each
stock's bars, the parents' own window; it sits mostly inside the design years, so it is information, not a second
holdout):

| | v8 → v10 | Alt v3 → Alt v4 | Calm v4 → v5 |
|---|---|---|---|
| Out-of-sample trades | 426 → 317 | 351 → 257 | 358 → 235 |
| Expectancy | +0.529R → +0.613R | +0.605R → +0.666R | +0.297R → +0.461R |
| Profit factor | 1.92 → 2.06 | 1.91 → 2.03 | 1.90 → 2.25 |
| Win rate | 34.3% → 33.4% | 31.9% → 32.7% | 21.5% → 24.3% |
| Pooled drawdown | 17.1% → 16.8% | 19.0% → 17.2% | 19.6% → 16.9% |
| Demo account | +172.7% → +173.2% | +96.0% → +154.9% | +83.3% → +106.4% |
| Demo drawdown | 11.8% → 11.0% | 17.7% (15% halt hit) → 9.4% | 11.0% → 7.6% |
| Gates | 6 of 6 → 6 of 6 | 6 of 6 → 6 of 6 | 6 of 6 → 6 of 6 |
| App grade | A 84.5 → A 86.4 | A 82.8 → A 87.0 | C 65.5 → C 77.9 |
| Job | `00d4c3698ecf` | `c8c83c5493ce` | `620c46fade26` |

Read plainly: more R a trade and a shallower drawdown on all three; the account gains a lot on Alt v4 and Calm v5
and nothing on v10 in this window (the same +173% from a quarter fewer trades). The win-rate rise seen in 2015-2017
(6 to 11 points) is 0 to 3 points here. A first run of the three from 2018-01-01 (jobs `7c16f65a3443`,
`27948fea9cac`, `428c8a5bd5c1`) used the wrong window and is not the graded one.

**The first run of the listing look died before any result (2026-12-05).** It was logged in
`data/results/research/round8/listing-coverage/holdout/looks.json` (sha256 `fe3512b9...`) and stopped in the Bybit
download at `SERAPHUSDT`: "Too many visits. Exceeded the API Rate Limit." No table was computed or printed. Bybit
sends that refusal as HTTP 200, so the download helper had cached it. Fix, download code only: `bybit_fetch.py` now
waits (15, 45, 120 seconds), drops the cached refusal and asks again; 2 cached refusals were removed. The pinned hash
of `bybit_fetch.py` in `holdout_look.py` changed with it, so the look script's own sha256 is now `b4efd928...`. The
rule, the groups and the pass conditions above are unchanged. The rerun is the one look.

**Holdout look (the one look, 2026-12-05, decisions 2024-07-01 to 2026-11-27;
`data/results/research/round8/listing-coverage/holdout/table.txt`, `results.json`, `trades_*.csv`):**

| Group | Trades / coins | Win | R (real funding) | 2x costs | PF | Same day on an old Binance coin (rule beats) | 2024 H2 / 2025 / 2026 |
|---|---|---|---|---|---|---|---|
| **Bybit, new (judged)** | 1,257 / 688 | 54.3% | +0.038 | -0.045 | 1.08 | +0.085 (2.0%) | +0.017 / +0.176 / -0.026 |
| of which listed with Binance | 338 / 198 | 56.8% | +0.076 | +0.053 | 1.18 | +0.178 (1.5%) | -0.153 / +0.178 / -0.079 |
| of which Bybit first, or never on Binance | 919 / 490 | 53.3% | +0.023 | -0.081 | 1.05 | +0.053 (14%) | +0.079 / +0.171 / -0.021 |
| Binance, perp first | 552 / 316 | 55.4% | +0.043 | +0.019 | 1.10 | +0.101 (4.5%) | -0.006 / +0.068 / +0.003 |
| of which perp only | 424 / 237 | 52.6% | -0.011 | -0.040 | 0.98 | +0.084 (2.0%) | -0.114 / +0.017 / -0.010 |
| of which spot within 3 days (the live rule's coins) | 128 / 79 | 64.8% | +0.220 | +0.215 | 1.61 | +0.137 (85%) | +0.192 / +0.255 / +0.088 |
| Bybit, coin already on Binance (placebo) | 104 / 57 | 54.8% | +0.041 | -0.037 | 1.09 | -0.015 (74%) | -0.155 / +0.141 / +0.038 |

**Bybit new listings: not adopted.** It fails conditions 2 (negative at 2x costs), 3 (profit factor 1.08) and 6
(old coins shorted on the same days earned more: the rule beats 2% of those draws). 701 of its 1,257 trades fall in
2026 at -0.026R; Bybit listed far more perps in 2026 than in any design year (79 new listings in 2024 H1 against 693
in the 29 holdout months). What those 2026 listings are (the download log shows stock-named symbols such as
`UBERUSDT` and `CSCOUSDT` among them) was not broken down: that would be a second look.
**Binance perp-only coins: no adoption**, as on design (424 trades, -0.011R).
**The live rule's own coins** (a spot pair within 3 days) still hold: 128 trades, 64.8% wins, +0.220R, in line with
round 7's look (+0.201R). So [[Crypto Listing Decay Short]] stays as it is, and it still cannot fire on perp-only
coins. `listing_age()` is not changed.

## Verdict (2026-12-05, D-164)

- **One change holds on unseen years: the buy-stop entry.** Three new versions: 52-Week High Hold v10, Alt v4, Calm
  Uptrend v5. More R a trade, a shallower drawdown, 6 to 11 points more win rate on 2015-2017 and 0 to 3 points on
  the official out-of-sample window. It does not make these strategies high-win-rate: 24% to 47% depending on the
  strategy and the years.
- **Everything else failed its own test:** the sector gate, Bybit and perp-only listings, unlock cliffs, signal
  ranking, strategy sets, the failed-breakout exit, volume gates. The four scouts found no other source with a
  tradable effect on free data.
- **Open:** the forward test of the new versions needs the live scan and the bot to place buy stops (D-138), and
  Rassam's choice of version; the one-tick slippage question is best answered by that forward test.

## Wired 2026-12-05 (D-165)

The buy-stop entry is live for IDX daily strategies: the scan plans the order, the Paper button and the IDX bot place
it as a paper stop order that lives `within_bars` trading days. v10 and Alt v4 are `forward-testing`; v8 and Alt v3
are `retired` as superseded. Calm v5 is scanned beside Calm v4. See [[Decision Log]] D-165 for how it works, the
evidence and the limits.
