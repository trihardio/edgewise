# Round 15 W4: existing crypto strategies, measured improvements (prereg, written 2026-12-13 before any result)

Brief: `../BRIEF.md`. Hard limits as the brief. Folder: `scripts/research/round15/w4_crypto_existing/`. Harness: `h.py`
(round 10 `existing_exec/lib.py` loaders re-pointed to the full window; the official engine `edgewise.backtest.engine`
runs every trade; no private simulator, so no reconciliation gap beyond the one in `selftest.py`).

## What is tested
Every retired crypto strategy the Screener runs as its watch list (`status: retired`, `market: crypto`): ICT Sweep CISD
POI v2 managed (1h, both sides), Crypto Trend Donchian v1 and v3 (daily; v7 = v3 plus a 1h confirmation, same BTC filter,
not run: round 10 A64 already measured its entry), Crash Rebound v2 (daily), Squeeze Breakout (daily). The bot's swing
limit plans (baseline already includes the round 14.5 fast-bear skip of swing longs, D-190, not redone), Listing Decay
Short (LDS) and Delisting Notice Short (DNS): sizing and gating by regime only.

## Unchanged books (the parents)
- ICT v2: the file as is (`strategies/ict-sweep-cisd-poi-v2.yaml`: swept + CISD + POI, min score 1 of 4, stop 0.1 ATR beyond
  the 12-bar extreme, 2.5R target, 48-bar time stop, half off at +1R and BE at +1R), market entry at the next open,
  both sides, 1h Binance USDT-M perp bars, universe = point-in-time top 100 perps by month (`perp_members_100.json`;
  the Screener scans more coins: said in the report), entries 2020-09..2026-10-31.
- Daily rules: the file as is, daily bars of Binance SPOT pairs (`spot_1d`, so the 2018-2019 design episodes exist),
  point-in-time top 100 (`pit_top100.json`), entries 2018..2026-10-31, perp-style costs (fee 0.05% a side, slippage 2 bps
  BTC/ETH, 10 bps others), funding: the real perp funding file where the trade is after the coin's first funding stamp,
  else 0.01% per 8h against the position. `batch.MODES['swing']` caps (126-day hard stop) as in rounds 2 and 10.
- Costs 1x and 2x (`Costs.scaled(2)`; 2x doubles funding paid, funding received unchanged, the round 10 convention).
- Swing plans, LDS, DNS: round 14.5's pools (`../../round14_5/b_crypto/out/pools.pkl`) and book machinery (`book.legs`,
  `book.summ`), decisions 2020-01-01..2026-12-11, baseline policy = P1f (swing long skipped while `fast_bear`, swing short
  0.3%, LDS 1% flat, DNS 0.25%).

## Splits
Intraday (ICT): design = signal bar before 2023-01-01; validation = 2023-01-01 on, whole and per year 2023, 2024, 2025,
2026 (to 2026-10-31). The validation years were read by earlier rounds for OTHER rules (D-150, rounds 6, 10, 11). Daily
rules: design = before 2022-01-01 (which holds the 2018-2019, 2019-11..2020-01 and 2021-06..08 bear episodes);
validation = 2022-01-01 on (holds the four validation bear episodes of round 14). Plans/LDS/DNS: 14.5's 2020-21 / 2022-26.
Labels: shared = `round14/regimes.py` (`regimes_crypto.csv`); fast-bear = BTC 30-day return < -15% (`data/regime.py`), both
read at the last CLOSED UTC day before the signal bar opens (daily bars: the signal bar's own day).

## Levers and how each is chosen (every state or hour set is chosen on DESIGN trades only)
- G_reg: shared-label states (bull / mixed / bear / none). A state stays on, per side, when its design mean R (1x, with
  funding) is > 0 and it has >= 30 design trades; no such state = the side is off. Parent trades are the evidence.
- G_fast: fast-bear on or off, same rule.
- G_vol: the signal bar's ATR(14) / close >= 3 x the coin's round-trip cost (majors 0.14%, alts 0.30%: fee 0.05 x 2 +
  slippage 2 or 10 bps x 2; so 0.42% / 0.90%). Not chosen from data. A gate that removes under 5% of a rule's signals is
  reported as a no-op and not counted as a version.
- G_tod (intraday only): UTC hour block of the signal bar (00-06, 06-12, 12-18, 18-24); kept per side when the block's
  design mean R > 0 with >= 30 design trades.
- G_all: the intersection of the gates that are individually design-positive; counted as one version.
- Exits and entry types: NOT re-run where the ledger says they were spent: ICT time stops, trails, take-early, managed
  plans and sniper limits (A25, A40, A64, A68), Donchian/Crash Rebound/Squeeze stop entries, sniper limits and managed
  exits (A25, A64, A68), swing plan early exits (D-182 `early_exits`, versions A1..G1). The report states each number.
  New exit/entry versions are run only where I find an untested one; each is counted.
- Plans/LDS/DNS: the same gates on the 14.5 pool (plan ATR% needs the walk files `crypto_round10/limit_plans` columns
  `atr`, `close`); sizing = a risk % by state, states chosen on design only; a state with < 30 design fills (plans) or
  < 20 design trades (LDS) cannot be chosen: reported descriptive only.

## Versions (budget 40 counted, 3 finalists)
Planned (27): ICT I0 parent, I1 G_reg, I2 G_fast, I3 G_vol, I4 G_tod, I5 G_all; Donchian v1 D0 parent, D1 G_reg, D2 G_fast,
D3 G_vol; Donchian v3 E0 parent, E1 G_reg; Crash Rebound C0 parent, C1 G_reg, C2 G_fast, C3 G_vol; Squeeze Q0 parent, Q1
G_reg, Q2 G_fast, Q3 G_vol; swing S0 baseline (P1f), S1 G_vol, S2 G_reg per side, S3 G_vol + G_reg; LDS L0 baseline, L1
sizing by shared label; DNS N0 baseline. The remaining 13 are for round 2 (refinements of a design-positive version,
chosen on design only). The final count is printed in the report; vol gates that are no-ops are not counted.

## Controls (for every version whose design mean R > 0; the parent always)
(a) random entries: same coins, same side, same UTC hour of day and same shared label as each real signal, same exits,
3 seeds; (b) the version's own signals shifted by a random 1-7 days (per signal), 3 seeds. "Beats a control" = the
version's mean R exceeds the control mean (over seeds) by >= 0.03R and exceeds every seed's mean.

## Pass rule (the brief's, unchanged)
Design: >= 30 trades; mean R > 0 with the day-clustered bootstrap 5th percentile > 0; PF >= 1.2; positive at 2x costs;
beats both controls. Validation: >= 30 trades; mean R > 0; positive at 2x; PF >= 1.1; positive without its best 3 coins
and best 10 entry days; beats the in-regime random control; positive in >= 3 of the 4 validation years it traded in (2026
counts with 10+ trades). A version that passes is a regime-filtered child: parent, its failed result and what is new are
named; it may go to paper at 0.25% only if it passes. Monte Carlo (5,000 day-clustered draws) for any proposed version.
Targets reported, never forced: win rate > 60% beside break-even win rate, planned R:R >= 2, trades a year.

## Demo account
100,000 USDT, equity-compounding on realised P&L (round 10 `lib.demo`), 1% and 0.25% risk, entries in time order, one
position per coin. Two readings: (P) the paper rule (D-108: no portfolio limits) and (L) with `config/risk.yaml` limits:
max open risk 5% of equity, no new trade after a 3% loss on the UTC day, position value <= 20% of equity (size scaled
down when the stop is closer than risk/20%), halt new entries while drawdown from peak >= 15% until equity makes a new
peak. Both at 1x and 2x costs.
