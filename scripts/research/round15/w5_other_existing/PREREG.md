# Round 15, W5 (non-crypto existing strategies): pre-registration

Written 2026-12-13 before any return of any version below was computed. Owner of the ask: Rassam ("improve all of the
existing strategies"). Hard limits: `round15/BRIEF.md`, `round14/BRIEF_COMMON.md`, `idx_round13/BRIEF_COMMON.md`. Writes only
in this folder. Paper trading only.

## What I had already read when I wrote this (no returns of mine)
Round 14 W1 `report.md` and its `out/regime_table.md` (the per-regime cells of the 8 hourly v3 rules and the 7 dailies),
round 14.5 A `book.md` / `hourly.md` / `PREREG.md` (the gate versions G1-G7, X1-X2, R1-R3, E1-E3, D1, the hourly H-OFF
and H-Q), the Decision Log D-164, D-182, D-186, D-187, D-190, `src/edgewise/screener/scan.py`, `forwardtest/bot.py`,
`data/regime.py`. So the hourly rules' bear and bull cells (all 8 lose in bull on the untuned Kaggle window; 6 lose in
bear) are KNOWN to me and to the lead. My gate rule below is mechanical and was written without computing a cell; the
disclosure stands: it is not a blind read.

## The set and the engine
1. **8 hourly IDX v3 rules** (`strategies/idx-intraday-*-v3.yaml`), universe A = the live top-60 by 20-session median
   value (point-in-time), engine = `edgewise.backtest.engine.run` through `idx_round13/w1_replay/w1_common.py`
   (`stock_run_spec`, `run_gated`, `member_mask`; costs = engine IDX costs with one tick of slippage a fill, 2x =
   `Costs.scaled(2)`; lots of 100; W1's drops: a trade that spans a split-like jump, an entry bar locked at the upper
   limit; a sell on a bar locked at the lower limit moves to the next unlocked open, as `run_trades.py`).
   Windows: **K** = Kaggle hourly 2020-04-16..2023-01-06 (rules never tuned on it); **A** = the app's hourly cache
   2024-12-03..2026-11-27 (the rules were tuned on it).
2. **7 IDX dailies** as wired in the working tree (`regime("idx") > 0` in six, `>= 0` where the YAML says so), through
   W1's `regime_table.run_stock` (engine) on W1's panel (838 stocks, 2000-2026-12-11), universe floors as below.
3. **3 US rules** (`nasdaq-gap-drift`, `nasdaq-oversold-reversal`, `nasdaq-harmonic-prz-swing`) through the official
   engine with the batch's own swing-mode spec (`batch.stock_spec(spec, "swing", ...)`), on the Nasdaq-100 list
   (`batch.universe_rows("ndx100")`, 101 stocks, current constituents: survivorship caveat), bars from
   `data/cache/round4_bars/` (2009-01-02..2026-11-27). SPY daily 2005-2026-12-11 fetched with yfinance into `data/`.
   US costs = `config/markets.yaml` US costs through the engine; 2x = `Costs.scaled(2)`.
`regime("idx")` is pinned to the shared label CSV by writing `rg._MEMO["idx"] = (closes, never-expire)` (the current
`regime.py` keeps CLOSES in `_MEMO` and labels them in `table()`; W1's `prime_regime` writes labels and now fails its own
probe, a harness fault reported in `report.md`). Checked: the DSL label equals `round14/regimes_idx.csv` on every session.
US label = the same rule on SPY closes (bull = close > SMA200 and SMA50 > SMA200; bear = mirror; mixed otherwise; first
200 sessions "none"), label of the signal session, fill at the next open.

## Splits (fixed)
- Daily IDX and US: **design = signal session before 2018-01-01**, **validation = 2018-01-01 to the last bar**
  (per BRIEF_COMMON; validation episodes as listed there). The US rules' own YAMLs start 2018-01-01 (gap drift,
  harmonic) or 2010 (oversold): their authors read 2018+; the US design window (2009-2017) is unread for the first two.
- Hourly: the data does not reach before 2020. **Deviation D1**: design = K (2020-04..2023-01), validation = A
  (2024-12..2026-11). K is the clean window for the rule (never tuned on); A is tuned-on for the rule's own parameters,
  so A's LEVEL is optimistic, but the GATE is chosen on K only, so A's difference gated-minus-unchanged is the read.
  Both windows contain bull, mixed and bear label sessions (K: 1,950 / 172 / 732 trades in W1's pickles; A: 1,685 /
  282 / 585). No reverse (A to K) selection is used; the cells of both windows are shown.

## Versions (cap 40; counted in the report)
**Hourly gate, 8 versions (H1-H8), one per rule.** Round 1 on K: for each rule and each label r in {bull, mixed, bear},
the engine run with entries allowed only when the label of the last session before the bar's day equals r (these 24 cell
runs are measurement of the unchanged rule's regime cells, not versions; they are shown for every rule). Allowed set
S(rule) = {r : K trades >= 15, K mean R > 0 at 1x AND at 2x}. The version = the rule gated to S: S = {bull}:
`regime("idx") > 0`; {mixed}: `regime("idx") == 0`; {bear}: `regime("idx") < 0`; {bull, mixed}: `>= 0`;
{mixed, bear}: `<= 0`; {bull, bear}: `regime("idx") != 0`; all three: no gate; empty: the rule is OFF (no version
trades, reported as "no regime works"). One validation read on A per rule. Cells with fewer than 15 trades on K do not
qualify (no evidence to switch ON).
**Daily IDX liquidity floor, 4 versions (L1-L4)** on the 7-rule book as wired (the lever: a floor on the 20-session mean
value traded, rule `sma(close * volume, 20) >= F`, expressible in the YAML). Why this lever: W1 and 14.5 tested the
book with F = Rp 5 bn, but the scan now covers every stock that traded in the last 20 sessions (scan.py `IDX_TRADED`,
`take_all`, `near_miss`, 2026-12-13) and the strategy YAMLs carry no floor. Not on the failed list (sector gate,
ranking, sets D-164; meta-labeling, 36 exit versions D-182; jump/EWMA/GARCH D-168; MSCI drift, lower entries D-186;
fundamentals filter D-092; confirmed trades D-162). L0 (F = Rp 0.1 bn, "what the scan can see") is a COVERAGE CHECK, read
on both windows as a diagnostic of the live path, not a candidate; candidates F = 1 bn (L1), 2 bn (L2), 10 bn (L3).
Choice: the candidate with the highest DESIGN demo-account return at 2x (median of the official 50 orders); one
validation read for the chosen one. The 5 bn book of 14.5 is the unchanged comparison (same engine, same panel).
(L counted as 4 versions with L0.)
**US, per rule (3 rules): gate G (3 versions), exit E1 and E2 (6 versions), combination C (up to 3 versions).**
- Gate: cells by SPY label of the signal session (post-hoc labels of the ungated engine trades) on design. Allowed set
  S = every label EXCEPT those with design trades >= 10 and mean R <= 0 at 2x. Gate = engine run with `long_entry` ANDed
  with S (no DSL function for SPY exists; wiring needs a new `regime("us")`, the lead's call).
- Exits (fixed list, design only chooses): oversold reversal E1 = no ATR target (keep `exit_when close > sma(close,20)`,
  time stop 126), E2 = stop 3 ATR instead of 5; gap drift E1 = time stop 10 instead of 20, E2 = time stop 40; harmonic
  E1 = target 8% instead of 12%, E2 = stop 3 ATR instead of 2. The exit chosen = the best design mean pct net at 2x among
  unchanged, E1, E2 (ties: unchanged); read on validation once, only if it differs from unchanged.
- C = chosen gate AND chosen exit together, run and read once, only if both were chosen.
Planned total: 8 + 4 + up to 12 = up to 24 of 40.

## Adoption and pass rules (mine are stricter than "no worse")
A change is **ADOPTED** (recommended to wire) when, against the unchanged rule or book, on VALIDATION:
(1) >= 20 trades (account version: >= 100); (2) mean R at 1x and 2x not lower, and for an account version return at 1x
and 2x higher with max drawdown no worse than 1.25x the unchanged one; (3) it beats the in-regime random control (a) by
mean R; (4) its design cell satisfied the selection rule (true by construction for gates). It is called **PROFITABLE**
only if validation mean R > 0 at 2x, the day-clustered bootstrap 5th percentile of mean R (5,000 draws) > 0, profit
factor >= 1.1, and it is positive without its best 5% of symbols, and it beats BOTH controls. Everything else is
reported as measured: "not adopted", "adopted but not profitable", or "OFF is the best this rule can do".
Every changed number is marked in-sample when its choice used validation cells.

## Controls and Monte Carlo (every adopted or finalist change)
(a) same stock, random bars inside the version's own regime set and its non-trigger conditions (hourly: the round 13
`controls.py` method with the gate ANDed in; US: random signal-free days of the same stock inside S), forced entries
through the official engine, same exits, 40 seeds, as many entries as the real trades; (b) the same signal timestamp
on a random other eligible stock (hourly: another universe-A stock whose own non-trigger conditions hold at that bar;
US: another Nasdaq-100 stock with a bar that day), 40 seeds. Monte Carlo: day-clustered bootstrap, 5,000 draws, of the
trade list (day = signal session), report the 5th / 50th / 95th percentile of mean R, total R and max drawdown at 1%
risk, and the chance of -5R before +5R in a random order of the resampled list. Demo account: the official
`batch.demo_account` (IDX Rp 100 m, lot 100; US 100,000, lot 1; 1% risk, `config/risk.yaml` limits, 50 seeded orders,
median) after the rule "a stock already held is not bought again" (`bot.why_not`) for the multi-rule books.
Bar sanity: W1's `cache/sanity.json` (daily panel) and the round 13 audit (hourly) are reused; the US bars and SPY get
a flat-bar, zero-open and gap-by-year count before use. Causality of the gate: the label of session t is read for bars
dated after t (hourly) or at t's close (daily); tested by truncating the index at a session and recomputing.

## Not tested, said now
No 1,000-stock hourly universe beyond A, no minute data, no new strategy (W5 improves existing rules), no
`regime("us")` DSL function (needs a src change), no US intraday rule.
