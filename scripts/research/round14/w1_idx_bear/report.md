# W1 IDX bear book: report (round 14, 2026-12-11)

Saved by the lead from the agent's hand-back (the agent could not write this file). Tables in `out/`
(`regime_table.md`, `families.md`, `baseline.md`). PREREG: `PREREG.md`, written before any return was computed; 4
logged deviations, none changes a rule or a cell.

## Verdict
- **Nothing passes; no finalist.** 16 versions in 5 families (cap 40). Every design-bear mean R (2000-2016) is
  negative; none passes validation (2018 to 2026-12-11).
- **Cash is the bear book.** 46 of 48 random-entry control means for the basket families are negative (−0.02 to
  −0.32R a trade).
- **Switch-off calls (rule fixed in the PREREG):**
  - OFF in bear: Calm v5, Elliott v11, Near-High Squeeze, Foreign Accumulation; hourly ABCD, Gap-Down Reversal,
    Prior-Day High Break, RSI2, Sweep Reclaim, VWAP Reclaim.
  - REDUCED in bear: v10, Alt v4, Turtle; hourly ORB and Squeeze Release. v10 and Alt v4 are below 0R at 2x costs in
    validation; all three daily REDUCED rules have a negative p5 and lost in the 2026 bear. The REDUCED calls rest on
    9 design trades for v10 and Alt v4: read them as "off, or a quarter size at most".
- **Bull:** the six daily price rules are ON. The hourly rules are OFF in bull: all 8 lose in the untuned Kaggle window
  (−0.15 to −0.42R); 6 were positive only in the window they were tuned on.
- **Targets:** no version reaches win rate > 60%, planned reward:risk ≥ 2 (exits are time/rule based, no planned
  target) or +3% net a trade.

## Novelty
- CAP: regime-filtered child of round 13 W3 F1 (drop-day washout, failed) and round 1 idea 2 (OOS −2.93%).
- RSL: relative of round 1 idea 3 (−1.69%) and the "Strong + breadth<40%" breakouts (OOS −8.6%).
- New this round: THR, FX (ECB rates; Yahoo IDR=X barred), DIV, and the regime table of the existing rules.

## What ran
- `fetch.py`: 838 listed stocks, Yahoo daily 2000-03-30..2026-12-11 (`use_cache=False`); ECB USD/IDR; Yahoo industry
  and dividend history for the 722 stocks ever above Rp 5 bn.
- `sanity.py` (bar sanity by year); `common.py`: dated price limits with sources (30% before 2008-10-13; 10% from
  2008-10-13; 20/10% from 2008-10-31, detikFinance 2008-10-31; 35/25/20% tiers from 2009-01-19, detikFinance
  2009-01-19; round 13 W3's schedule from 2015), the simulator, the metrics.
- `reconcile.py`: simulator matches the engine on 2,099 trades, |dR| = 0.
- `regime_table.py`, `analyze_existing.py` (task 2); `families.py` (50 control draws); `rsl.py` (engine,
  `specs/rsl-*.yaml`, 5 control draws); `tables.py`, `baseline.py`.

## Task 2: bear cells (trades, mean R at 1x / 2x; design before 2018, validation from 2018)

| rule | bull / mixed / bear | design | validation | 2026 bear episode |
|---|---|---|---|---|
| v10 | ON / REDUCED / REDUCED | 9, +0.305 / +0.091 | 79, +0.096 / −0.026 | 18, −0.329 |
| Alt v4 | ON / REDUCED / REDUCED | 9, +0.874 / +0.745 | 61, +0.078 / −0.040 | 27, −0.344 |
| Calm v5 | ON / REDUCED / OFF | 11, −0.142 | 73, −0.163 | 25, −0.360 |
| Elliott v11 | ON / REDUCED / OFF | 4, −1.090 | 55, −0.142 | 20, −0.860 |
| Near-High Squeeze | ON / REDUCED / OFF | 5, −0.969 | 37, −0.016 | 15, −0.430 |
| Turtle | ON / ON / REDUCED | 7, −0.444 | 80, +0.175 / +0.060 | 44, −0.062 |
| Foreign Accumulation | REDUCED / REDUCED / OFF | 0 | 260, −0.003 / −0.155 | 105, −0.357 |

Hourly, bear (trades, mean R; tuned app window / untuned Kaggle window): ORB 70, +0.815 tuned, +0.051 untuned,
−0.215 untuned at 2x; Squeeze Release 45, +0.370 / +0.231; RSI2 157, −0.284; VWAP Reclaim 206, −0.109; Sweep Reclaim
87, −0.227; Prior-Day High Break 45, −0.206; Gap-Down Reversal 32, −0.122; ABCD 14, −0.238.

## Task 3: the 16 versions (bear cells, mean R at 1x)

| version | design / validation | control a (design / validation) | validation win (BE) |
|---|---|---|---|
| CAP-B25-H10 | −0.373 / −0.158 | −0.187 / −0.184 | 45% (58%) |
| CAP-B25-H20 | −0.539 / −0.229 | −0.209 / −0.211 | 38% (52%) |
| CAP-B30-H10 | −0.174 / −0.182 | −0.189 / −0.159 | 42% (56%) |
| CAP-B30-H20 | −0.229 / −0.210 | −0.267 / −0.204 | 38% (49%) |
| THR-H20 | −0.259 / +0.075 | (4 events each) | 51% (47%) |
| THR-H40 | −0.013 / +0.115 | (4 events each) | 50% (44%) |
| FX-T1-H10 | −0.222 / −0.176 | | |
| FX-T1-H20 | −0.131 / −0.130 | | |
| FX-T2-H10 | −0.062 / −0.197 | | |
| FX-T2-H20 | −0.049 / −0.355 | | |
| DIV-Y | −0.029 / −0.060 | top-10 liquid control −0.165 / −0.124 | |
| DIV-YB | −0.196 / −0.023 | | |
| RSL-M10-E1 | −0.032 / −0.121 | | 15% (22%) |
| RSL-M10-E2 | −0.056 / −0.059 | | 18% (21%) |
| RSL-M30-E1 | −0.007 / −0.088 | | 16% (20%) |
| RSL-M30-E2 | −0.083 / −0.010 | | 20% (21%) |

At 2x costs every version is negative in design. CAP is no better than a random bear day (validation within 0.03R of
control a). THR has only 8 events. FX also loses in every bull cell (−0.19 to −0.33R). RSL loses −0.22 to −0.31R in
2026; its only good episode is the 2025 H1 bear (+0.18 to +0.60R).

## Task 4: demo account per bear episode (Rp 100 m, 1% risk, risk.yaml limits; cash = 0% everywhere), % return

| episode | IHSG | CAP-B25-H10 | THR-H40 | FX-T1-H20 | DIV-YB | RSL-M30-E2 | v10 (bear trades) | Alt v4 (bear trades) |
|---|---|---|---|---|---|---|---|---|
| 2008-09 | −29.2% | −9.2 | – | −17.1 | +0.5 | −6.2 | +2.7 | +4.2 |
| 2015 | −5.9% | −18.3 | | −3.5 | | | | |
| 2019-20 | −18.1% | −10.0 | +1.7 | +2.0 | −3.0 | +9.1 | −2.1 | +3.2 |
| 2025 H1 | −1.6% | −6.5 | +6.0 | +7.5 | −3.8 | −3.1 | +17.1 | +3.5 |
| 2026 | −25.5% | +0.5 | −2.3 | −14.8 | −4.8 | −14.9 | −4.3 | −0.4 |

In the three deep falls every book lost less than IHSG; in 2015 CAP lost more. None beats cash across the episodes.

## Not tested
Options and closing-auction income (other workstreams); the run-up to the dividend cum date (no point-in-time
announcement dates); palm-oil exporters (Yahoo's "Farm Products" also holds poultry); delisted stocks.

## Faults
1. The engine does not model ARA/ARB: 374 of 10,387 trades exit on a bar that closed at the lower limit.
2. Ticks are charged on split-adjusted prices (overstates costs in old years).
3. Yahoo copies the close into the open on 55-98% of liquid bars in 2006-2014.
4. `data/regime.py` started its IHSG history in 2007 (NaN before about 2007-10) and reloads IHSG every 10 minutes per
   process; pinned to `regimes_idx.csv` in this process only. (Lead: START moved to 2000-01-01 the same day.)
5. ECB IDR starts 2005-04-01.
6. v10 and Alt v4 did fire through the engine in the live bear (MBSS 10-05, BDMN 10-06, AYAM 11-30), all before the bot
   was wired on 12-05 (D-165): "11 weeks of nothing" holds only for the breadth-gated rules.
7. 16 Yahoo rows have high < low (dropped). The exporter list is 59 of 722 liquid stocks, Yahoo's classification today.
