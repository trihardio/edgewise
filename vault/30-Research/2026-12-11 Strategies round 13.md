---
type: research
market: [idx, crypto]
tags: [research, backtest, idx, crypto, round-13, intraday, hourly, minute-bars, events, entries]
source: claude
updated: 2026-12-11
---
# Strategies round 13: IDX intraday on bars nobody had seen, IDX events, crypto intraday (2026-12-11)

Asked by Rassam on 2026-12-11: "another round of improving strategies, backtest, learning from closed trades and
current positions. i want: higher RR per trade; better entries at lower prices; intraday picks. this is a must. you
must both improve the current ones, make new ones; overall improve all strategies so when forward test it makes profit;
high Winrate on all strategies; focus on idx and crypto", with "you are allowed to spawn as many subagents" and, after
the first launch, "do all subagents in opus 5.5 or sonnet 5.5 model". Paper only. Decision: [[Decision Log]] D-186.

## Verdict
- **Nothing passed. No strategy file changed.** Five workstreams, each with rules written before any result
  (`PREREG.md` in its folder): 5 new IDX hourly families (19 versions), 16 changes to the 8 hourly strategies, 6 entry
  variants and 3 sub-hourly families on minute bars, 5 IDX daily event families (17 cells), 5 crypto intraday
  families (28 cells). Four finalists reached a held-back window and all four failed it.
- **The 8 IDX hourly strategies fail on bars they were never tuned on** (2020-04 to 2023-01). Six lose money; ABCD
  and Squeeze are positive inside the noise. Their status is Rassam's call (open question in D-186).
- **"Better entries at lower prices" costs money, measured three new ways**: on the true minute path after a daily
  buy stop, on hourly limits below the 8 hourly signals, and on higher sell limits for the crypto listing short. A
  resting order fills the trades that go wrong and misses the ones that run.
- **No version anywhere reached a win rate above 60% with reward:risk of 2 or more and a profit.**
- Three code faults were found and fixed (prior-day levels, prior-week levels, the day VWAP on a zero-volume first
  bar). One data fault was found and not fixed: the app's daily opens.

## New data this round
Kaggle `muamkh/ihsgstockdata` (Yahoo-sourced, CC BY-NC 4.0, free, no login): IDX hourly bars 2020-04-16 to 2023-01-06
for 806 stocks and 1-minute bars 2021-11-01 to 2023-01-06 for 787, in `data/cache/kaggle_ihsg/` (3.5 GB, not in git).
The app's own hourly cache starts 2024-12-03, so no earlier round had read these bars. Loader and audit:
`scripts/research/idx_round13/kaggle_bars.py` (drops grid filler rows at 12:00 and 16:00, bad prints such as a low of 1
in the 15:00 bar of 2022-06-24 on 128 stocks, and rows of zeros; lists 24 stocks with split-like gaps). The window sits
inside the pandemic trading hours: trades 09:00-11:29 and 13:30 to about 14:49, closing print at 15:00, on all five
weekdays (measured on the minute bars), so 6 hourly bars a day against 7 in the live cache. The 09:00 hourly bar has
volume 0 on 79% of bars (91% on BBCA in the live cache). Details: [[Data Sources]].

## The forward test, read first
- `data/portfolio/paper.json`, 2026-12-11 07:00 UTC. Crypto: 270 closed trades, realized −0.66%, open +1.02%. IDX: no
  closed trade, one open (INTP, −0.32R). Six crypto trades closed since round 12's read; nothing new to learn from
  them (round 12 took the record apart, D-184).
- **The IDX bot fires nothing.** Every check on 2026-12-08 and 12-09: 8 hourly strategies × 60 stocks and 7 daily ×
  259 stocks, 0 setups. Cause (W1): the gate `breadth(50) > 0.5` was true on 0.0% of bars from 2026-10-19 to
  2026-11-27 (the share of stocks above their 50-day average was 5-18%, and 20-27% up to 2026-12-10); it was last above
  0.5 on 2026-09-24. With the gate shut, VWAP Reclaim alone had 94 bars where every other condition held. IHSG fell
  from 6,018 (2026-10-02) to 5,263 (2026-11-27).

## W1. Frozen replay of the 8 hourly strategies (Sonnet 5.5)
Unchanged YAMLs through the official engine, fees plus one tick a fill, the live scan's top-60 rule rebuilt for each
day. Checked by the lead: an independent run on 8 stocks reproduced 43 of 43 trades with the same R.

| Strategy | Trades | Win % (break-even) | Mean R | PF | Demo account | 2× costs |
|---|---|---|---|---|---|---|
| ABCD Reversal | 25 | 16.0 (15.2) | +0.023 | 1.06 | +0.5% | −0.19R |
| Gap-Down Reversal | 105 | 39.0 (59.2) | −0.359 | 0.44 | −23.8% | −0.52R |
| Opening Range Break | 141 | 28.4 (40.1) | −0.280 | 0.59 | −10.0% | −0.56R |
| Prior-Day High Break | 121 | 30.6 (41.8) | −0.282 | 0.61 | −8.8% | −0.52R |
| RSI-2 Snapback | 367 | 28.9 (43.3) | −0.318 | 0.53 | −33.5% | −0.55R |
| Squeeze Release | 75 | 34.7 (32.2) | +0.075 | 1.12 | +15.1% | −0.17R |
| Prior-Day Low Sweep (sweep-reclaim) | 188 | 28.7 (34.8) | −0.143 | 0.76 | −12.8% | −0.37R |
| VWAP Reclaim | 400 | 32.2 (41.1) | −0.198 | 0.68 | −30.0% | −0.45R |

- All 8 fail the rule set before the run (mean R above 0, day-clustered bootstrap 5th percentile above 0, PF 1.3 or
  more, positive at 2× costs). Every strategy is negative in 2021 and in 2022. None passes the same rule on its own
  design window (closest: Opening Range Break, 5th percentile −0.014).
- On every stock above Rp 5 bn a day (the wider row) all 8 are negative on the replay.
- A bar-count rescale for the 6-bar day (diagnostic) leaves all 8 failing.
- Fixing the prior-day fault (below) does not rescue the three strategies that use it: their replay stays negative.
- Tables: `scripts/research/idx_round13/w1_replay/tables.md`, `report.md`.

## W2. New hourly families and changes to the 8 (Opus 5.5)
Design on the live cache (2024-12 to 2026-11) plus the older bars to 2021-10; held back: 2021-11 to 2023-01.
- **Five new families, 19 versions, all lose on the 2024-26 window**: opening-flush limit, lunch-break washout,
  heavyweight overreaction, the day after a fall of 6.5% or more (bought at the next open: demo −76% and −68%), closing
  strength sold at the next open. None reached the held-back bars.
- **Closing strength carries real information** (beats both random controls by 0.14-0.35R in both windows) but after
  costs it paid only in 2020-21 and its reward:risk is 1:1.
- **A limit 0.5 ATR below the signal, on the 8 strategies: 0 of 8.** In all 16 strategy-window cells the filled trades
  were worse than the unfilled ones (VWAP Reclaim, 2024-26: −0.29R on 257 filled against +0.82R on 151 unfilled).
- **A 3R target with the soft time stop removed** qualified on design for RSI-2 and Gap-Down and failed the held-back
  look: RSI-2 −0.54R, 14.9% wins against a 32.1% break-even; Gap-Down −0.44R.

## W5. Minute bars: entries for the daily strategies, sub-hourly families (Opus 5.5)
Design set: entries 2021-11-01 to 2022-06-30. No version qualified, so the held-back months (2022-07-01 to 2023-01-06;
353 signals and 5,512 trades) were never read and stay clean.
- **Seven daily strategies, 394 signals, baseline +0.491R a signal.** After the buy stop triggers, price comes back to
  the trigger on 9 of 10 signals, but the saving is about 2 ticks (0.09R) and the limit misses 9 of the 47 trades that
  ran past +4R. No entry variant beat the baseline with a positive 5th percentile, and a fill at a random minute after
  the trigger averaged +0.512R.
- **In liquid names the daily strategies lost in this window.** Above the live scan's Rp 5 bn floor (244 signals):
  −0.055R a signal, PF 0.90, 21.7% wins against a 23.6% break-even. The profit sat in names below the floor.
- **Three sub-hourly families all lose**: buying strong closers at the close (−0.675R; a random liquid close does the
  same), a session-2 VWAP reload (−0.68R to −0.87R), and the closing-auction markdown, the only one with a real gross
  edge (+0.49% a trade before costs, −0.166R after: smaller than fees plus a tick).

## W3. IDX daily short-hold event families (Opus 5.5)
Design 2015-2019, validation 2020-2022, held back 2023-01 to 2026-11-27.
- **MSCI review flows, on new free data** (96 public review PDFs, 2015-2026): buy the next open after the
  announcement, sell at the effective-date close. Design +0.303R and validation +0.476R on 57 trades (59.6% wins against
  36.1%); the one held-back look fails: 31 trades, −0.141R, 38.7% wins against 48.3%, PF 0.68.
- **Market washout rebound** (IHSG down 2.5% or more, top 20 liquid names, 3-5 sessions): no cell positive in both
  windows; best pooled +0.018R. The leaders beat their own random days, not the costs.
- **Rebound after a lower-limit lock**: −0.06R to −0.14R on about 2,200 trades, negative under every limit regime.
- **Holiday-break run-up**: −0.15R; costs take the whole effect.
- **Overnight against intraday** (descriptive): overnight +0.07% to +0.21% a night before costs in every year, intraday
  −0.22% to +0.01%; two ticks alone cost 0.78-0.89%.

## W4. Crypto intraday (Opus 5.5)
BTC and ETH perps on 1-minute bars (round trip 0.14%); design to 2023, validation to 2025-03, held back 2025-04 to
2026-11-27.
- **US macro releases** (CPI, FOMC, NFP; follow or fade the first 5-15 minutes): negative in all 8 design cells.
- **CME weekend gap, follow, 24 hours**: design +0.216R, validation +0.398R, held-back look −0.071R (35.1% wins against
  37.8%). By year the edge lived in 2022-2024 only. Fading the gap lost in every cell.
- **US session into the NYSE close** and **funding stamps**: negative on design, some even before costs.
- **Listing Decay Short with a higher sell limit** (+2%, +4%): worse than the parent by 0.07-0.19R a signal; the limit
  misses the coins that fall at once. The parent re-simulates as before (+0.254R design, +0.229R validation).
- Ledger rows R13-1 to R13-5 in [[Crypto research ledger]].

## Faults found
**Fixed (D-186), `src/edgewise/ta/library.py`, tests in `tests/test_strategy_engine.py` that fail on the old code:**
1. `prior_period()` shifted by calendar day, so `pdh()`, `pdl()`, `pdc()` and daily pivots were empty on every Monday
   and after every holiday (24% of IDX hourly bars). Used by Prior-Day High Break, Prior-Day Low Sweep, Gap-Down
   Reversal.
2. The same function labelled a week by its last day, so `pwh()` and `pwl()` read the week before last on every bar
   except Sunday 00:00 (checked on BTC: 64,603 returned, the true prior-week high was 61,500). No strategy file uses
   them.
3. `anchored_vwap()` was empty on the first bar of a day when that bar's volume is 0, so VWAP Reclaim could not fire
   on the 10:00 bar on 88% of live days. With nothing traded yet the VWAP is now the bar's typical price.
Saved grades of the strategies above were computed before the fix and change only when a job is rerun.

**Not fixed, on the [[Dev Board]]:**
- The app's Yahoo daily open differs from the first traded minute by more than one tick on 21-23% of stock-days in
  2021-11 to 2023-01 (BBCA 16 of 293 days, TLKM 34 of 277; recounted by the lead). In that window the engine recorded
  8 buy-stop fills that never triggered on the minute bars, and 19 of 115 expired orders did trigger. Every IDX daily
  backtest that fills at the open or on a gap carries this error.
- `engine.Costs.slip` reads the tick band from the split-adjusted price (about 0.01R here).
- WIKA and PTPP are missing from the app's IDX list; round 8's `lq45_evaluations_2018plus.csv` holds 30-34 members
  from 2021-07.

## Windows spent and windows still clean
- Spent: the hourly bars 2020-04 to 2023-01 for the 8 frozen strategies; 2020-04 to 2021-10 for new hourly designs;
  2021-11 to 2023-01 (hourly) for RSI-2 and Gap-Down and their target change; minute bars to 2022-06-30; IDX daily
  2023-2026 for the MSCI rule; BTC/ETH 2025-04 to 2026-11 for the CME gap.
- Clean: minute bars 2022-07-01 to 2023-01-06 (no look taken); hourly 2021-11 to 2023-01 for any family other than
  those two; the held-back windows of every family that failed at design.

## Not tested
The closing markdown with a larger threshold (the only gross edge; needs a new prereg and proof that post-closing
orders fill); 15-minute designs (the minute set covers only the held-back window of the hourly work); FTSE and LQ45
rebalances; options expiry and order-flow data in crypto (no free history, or effects of seconds against 0.14%); alts
for the crypto majors families (costs of about 0.4%); delisted stocks (the Kaggle list is the January 2023 listing).

## Files
`scripts/research/idx_round13/` (`BRIEF_COMMON.md`, `kaggle_bars.py`, `fetch_kaggle.py`, `w1_replay/`, `w2_hourly/`,
`w3_events/`, `w5_minutes/`, each with `PREREG.md` and `report.md`), `scripts/research/crypto_round13/`; results in
`data/results/research/idx_round13/` and `data/results/research/crypto_round13/`.

## Related
[[2026-12-10 IDX strategies round 12]] · [[2026-12-10 Crypto strategies round 12]] · [[2026-11-26 Why known setups fail on IDX]]
· [[2026-12-05 IDX strategies round 7, trade anatomy]] · [[2026-11-28 IDX strategies round 5]] · [[Crypto research ledger]]
· [[IDX Intraday VWAP Reclaim]] · [[IDX Intraday RSI-2 Snapback]] · [[IDX Intraday Opening Range Break]]
· [[IDX Intraday Prior-Day High Break]] · [[IDX Intraday Prior-Day Low Sweep]] · [[IDX Intraday Gap-Down Reversal]]
· [[IDX Intraday Squeeze Release]] · [[IDX Intraday ABCD Reversal]] · [[Crypto Listing Decay Short]]
