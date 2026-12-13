# C (round 14.5): V36 adjustments, plateau, execution cost, forward odds. Pre-registration

Written 2026-12-13 before any new result was computed. Rules: `../BRIEF.md`. Starting point: `../../round14/w3_options/`
(`report.md`, `PREREG.md`, `PAPER_SPEC.md`, `finalists.md`, code `sim.py`, `enginep.py`, `run.py`, `sens.py`, caches).
No data is refetched except two public Deribit documentation pages (fees, combo books) and one live `get_combo_ids`
call. Nothing in `src/`, `strategies/`, `config/`, `vault/`, `tests/`, `ui/`, `data/portfolio/` is touched.

Facts already known before this file (not results of this round): V36 = weekly iron condor, sell 0.30 delta / buy 0.10
delta, 7 days, hold, only when DVOL at Friday 08:00 UTC >= median of its own previous 365 days of 08:00 values (F2);
BTC and ETH. Round 14 numbers (engine M): design 2021-04..2022-12 +0.257R on 47 trades; validation 2023-01..2026-12
+0.060R on 167 trades; validation 2x costs +0.008R; combo-fee +0.072R (single number in the report); engine P (prints
2024-11..2026-12) +0.118R on 86 trades. Sensitivity already in round 14 (`out/sens_V36.csv`): F2 cut at the 40th
percentile +0.017R, 60th +0.090R in validation.

## Rule for reading results (fixed now)
- Engines are the round 14 ones, unchanged: engine M = `sim.trade_m` (Black-76, DVOL x pooled k table, measured
  half-spreads, daily check not needed for hold), engine P = `enginep.trade_p` (prints smile, hold only).
  Design = entries before 2023-01-01, validation = entries from 2023-01-01, all as in round 14.
- No version is selected. Nothing here changes V36's parameters in the paper rule on its own: a change is proposed only
  if (a) it is an execution cost cut documented by Deribit, or (b) the evidence comes from design data alone.
- Validation numbers beside design numbers are shown for information. A neighbour cell that beats V36 in validation is
  NOT adopted (the validation window is already spent on the V36 pass/fail).

## Task 1: plateau check (report only). 11 versions
Same entry days as V36 (every Friday 08:00 UTC, BTC and ETH separately, F2 on), same costs, hold, 7 days.

| ID | short delta | wing delta | F2 cut (percentile of trailing 365-day 08:00 DVOL) |
|---|---|---|---|
| P00 | 0.30 | 0.10 | 50 (this is V36; reproduced as a check, must give 47 / 167 trades and +0.257 / +0.060R) |
| P01 | 0.25 | 0.05 | 50 |
| P02 | 0.25 | 0.10 | 50 |
| P03 | 0.25 | 0.15 | 50 |
| P04 | 0.30 | 0.05 | 50 |
| P05 | 0.30 | 0.15 | 50 |
| P06 | 0.35 | 0.05 | 50 |
| P07 | 0.35 | 0.10 | 50 |
| P08 | 0.35 | 0.15 | 50 |
| P09 | 0.30 | 0.10 | 45 (trade when the share of trailing values strictly below today's is >= 0.45) |
| P10 | 0.30 | 0.10 | 55 |

F2 at the 50th percentile is the round 14 rule (`pct_ok`: DVOL >= median); the 45/55 rows use the `sens.py` definition
(share of trailing 08:00 values strictly below today's, at least 90 values). P00 is recomputed with both definitions
as a check that they agree on the sample (`sens.py` base case reproduced +0.0598 on 167 trades).

Reported per version, design and validation side by side, engine M: trades, win %, break-even win %, mean R, PF, mean R
at 2x costs (2x fees and 2x half-spread, as round 14), BTC and ETH mean R; engine P (prints, 2024-11..2026-12): trades
and mean R at 1x and 2x costs. Week-clustered bootstrap 5th percentile of the validation mean R for P00 only.

**Plateau or peak (rule fixed now).** The 10 neighbours of V36 are P01-P10. In validation at 1x costs:
- PLATEAU if at least 7 of the 10 have mean R > 0, and the median of the 10 is at least half of V36's validation mean R;
- PEAK if V36's validation mean R is more than twice the median of the 10, or at most 3 of the 10 are > 0;
- otherwise RIDGE (positive in one direction only; named by direction).
The same test is run on design, on engine P, and at 2x costs, and all four are stated. The 2x-costs verdict decides
whether the thin edge survives the neighbourhood.

## Task 2: execution changes that do not change the signal
(a) Deribit combo-order fee. The fee text is read from Deribit's public help centre (article "Fees", Zendesk JSON
endpoint, article updated 2026-12-11; article "Combo Books", updated 2026-09-07), both read 2026-12-13, and quoted in
the report. Rule as read: fees of all buy legs are summed, fees of all sell legs are summed, the direction with the
lower sum is reduced to zero; per-leg fee = min(3 bp of underlying, 12.5% of the leg price) is applied first; the
discount applies to trading fees only, not delivery fees. This is the `combo=True` branch already in `sim.trade_m`
(fees_in = max(sold-legs fees, bought-legs fees)); engine P is run with the same rule by replacing its fee function.
Version **E1** = V36 with the combo fee (engine M design and validation, 1x and 2x costs; engine P). Spread unchanged.
Liquidity of an ICOND combo book (Deribit lists the iron condor as an allowed combo type; a live `get_combo_ids` count
of active ICOND books is taken) is reported but is NOT modelled: the fee cut is not a fill-price assumption.
(b) Skip a coin-week when a leg's quoted spread is wider than a cut. NOT run: option prints start 2024-11-21, so no
design-period spread (entries before 2023) exists to choose a cut from, and any cut chosen from prints would be chosen
inside the validation window. Stated as untested. The paper spec already logs bid and ask per leg, so the forward test
can score it later.

## Task 3: forward odds of the paper test
Rules (BRIEF, `PAPER_SPEC.md`): 0.25% risk a trade; stop at -5R total (cumulative sum of trade R); after 30 trades,
average below 0R = stop; at 30+ trades, average >= +0.15R = promotion flagged; between = still running.
Sources of trades (each separately): (S1) engine M validation, base costs, the 167 V36 trades
(`../../round14/w3_options/out/fin_trades_V36.csv`); (S2) engine P, prints-priced V36, base costs, 2024-11-22..
2026-12-04; (S3) engine M validation at 2x costs (the stress case); (S4) engine M validation with the combo fee (E1).
Resampling unit: the Friday (week), all validation Fridays 2023-01-06..2026-12-04 (205; for S2 the 2024-11-22..
2026-12-04 Fridays), including weeks with no trade, so the pace is part of the answer. One draw of a week brings both
coins' trades of that week. 20,000 simulated forward tests per source.
- Plug-in version: weeks drawn iid from the sample (true mean = sample mean).
- Block version: 8 consecutive Fridays drawn as one block (keeps F2 on/off runs and crash weeks together).
- Parameter-uncertainty version: each simulated test first draws its own history by resampling the sample's weeks (iid),
  then draws its forward weeks from that history (nested bootstrap: the true mean is itself uncertain).
Output per source and version: P(stopped by -5R before trade 30), P(stopped at trade 30 by average < 0), P(promotion
flag at trade 30), P(still running at trade 30), median weeks to trade 30, 5/50/95th percentile of total R at trade 30
(unconditional, as if the test were not stopped). Second horizon at 60 trades (same rule applied each trade from trade 30
on; first passage), reported as a secondary line. Selection bias is not modelled in the bootstrap (V36 was the best of 38
on design); the text says so and the S3 (2x costs) line is the low case.

## Task 4: V36 in each bear episode vs the books' losses
One table from numbers already in `../../round14/w3_options/out/fin_episodes.csv`, `../../round14/w1_idx_bear/report.md`
and `../../round14/w2_crypto_bear/report.md`; for IDX bear windows V36's trades are summed by entry date from
`fin_trades_V36.csv` (a slice of an existing trade list, no new search). No new strategy numbers.

## Version count
11 (P00-P10) + E1 = 12 versions, limit 20. No finalist is chosen (report-only round).

## Files
`run_plateau.py` (Task 1, E1), `forward.py` (Task 3), `episodes.py` (Task 4), outputs in `out/`, `report.md`,
`changes.md`.

## Deviations (added after the results; the hash in `PREREG.sha256` covers the file as it stood before this section)
- D1: forward source S5 (engine P prints at 2x costs) added to Task 3; it needs no new trade, only the existing P 2x trades.
- D2: two descriptive extras not in this file, run after the plateau table was read: `paired.py` (neighbour minus V36 on
  the same coin-Fridays, design, validation, prints; tail and drawdown of the neighbours that beat V36) and `pace.py`
  (historical replay of weeks to 30 trades from each start Friday). They select nothing and add no version.
  P10 is a subset of P00 (same strikes, stricter cut), so its paired difference is 0 by construction and it is left out.
- D3: dates. The Mac clock read 2026-12-12 19:13 to 19:18 UTC while the documentation pages and the live combo list were
  read; that is 2026-12-13 in Rassam's time zone. The pre-registration text says 2026-12-13.
- D4: engine P's combo fee was applied by replacing `enginep.fee` with a function that zeroes the lower-fee direction
  (legs ordered short put, wing put, short call, wing call, asserted to 4 legs). It reproduces engine M's combo effect
  (+0.011R against +0.012R), which is the check.
- D5: horizons. The config text is "30+ closed trades averaging below kill_mean_r", so the coded rule is checked at every
  trade from 30 on. The 30-trade horizon stays the registered reading; the 60-trade line was added in this file as a
  secondary line and a 100-trade horizon was added afterwards (same simulated tests, nothing redrawn: the 30-trade columns
  are identical before and after, checked in `out/forward_table_v1.csv`).
