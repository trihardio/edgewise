# Round 15 W4: every existing crypto strategy, measured (2026-12-13)

Folder `scripts/research/round15/w4_crypto_existing/`. Prereg `PREREG.md` (sha256 in `PREREG.sha256`), addenda
`PREREG_ADDENDUM_1.md` (1, 1b, 1c; sha256 file beside it), deviations `DEVIATIONS.md`, edits for the lead `changes.md`.
Every table: `out/` (`versions.md`, `cells-*.md`, `block-*.md`, `book15.md`, `demo_validation.md`, `sanity.json`).

## Verdict
**No version passes the paper-route rule; no finalist (0 of 3); nothing to wire.** 36 versions counted of 40.
- **ICT Sweep CISD POI v2 managed (and v3, v4, v5): stays retired, nothing to gate.** 565 point-in-time top-100 perps,
  122,052 trades 2020-09..2026-10: design (to 2022-12-31) -0.098R, validation (2023-26) -0.142R, 2x costs -0.219R / -0.293R.
  All 18 cells (3 labels x 2 sides, fast-bear on/off x 2 sides, four 6-hour UTC blocks x 2 sides) are negative in design,
  so no gate can be chosen on design. The trigger is real but small: it beats random entries (same coin, side, hour, label,
  exits) by +0.070R (design) and +0.078R (validation), and costs take 0.12R to 0.15R a trade, so the rule is about 0R before costs.
  Best volatility gate (ATR% >= 20x round-trip cost, 751 validation trades): -0.025R, 2x -0.065R. 24-bar and 12-bar time
  stops: -0.147R and -0.153R (parent -0.142R). Paper's -0.476R short / -0.121R long (23 / 21 trades) against the backtest's -0.101R short / -0.182R long:
  the shorts are 1.7 standard errors worse (one SE = 0.22R for 23 trades), the longs 0.3 SE better.
- **Crash Rebound v2 is the one retired rule with a live-looking validation, and its profit is ten days.** Spot daily, PIT top
  100, 2018-2026-10: design +0.121R (372 tr), validation 2022-26 +0.405R (587 tr, 68.3% wins, break-even 41.9%, PF 2.99,
  2x +0.379R) but 2025 +0.019R and 2026 +0.091R, and the top 10 entry days (23 to 60 coins signalling on one market-wide
  crash day) carry 252R of the 237R total (-0.07R without the best 3 coins and best 10 days). The regime gate chosen on design
  (bull off; in design bull -0.134R n=171, bear +0.306R n=90, mixed +0.385R n=108) lifts design to +0.360R (215 tr, b5 +0.039) and validation
  to +0.466R (351 tr, 2x +0.436R, PF 3.08) but fails the paper-route rule on 2 items (design: does not beat the shift control;
  validation: -0.45R without its best 3 coins and 10 days). Not a paper candidate. Exact DSL line, verified: `changes.md` B.
- **Donchian v1, v3 and Squeeze: gates are no-ops.** v3 and Squeeze require BTC above its SMA200 and all three require the coin above its 100-day EMA, which keeps them out of
  bear and fast-bear states already (the regime, fast-bear and volatility gates remove 0.0% to 2.8% of trades). Validation 2022-26: v1 +0.006R (2x -0.055R), v3 +0.116R
  (2x +0.011R), Squeeze +0.119R (2x +0.043R); day-clustered 5th percentile -0.13R for each. Squeeze fails exactly one rule item
  (validation without best 3 coins and 10 days: -0.29R), v3 two, v1 five. Choosing "the best design state" picks bull
  (design +2.0R to +2.4R, 2020-21) and loses in validation (-0.019R, -0.078R, -0.029R).
- **Swing limit plans (baseline = round 14.5's fast-bear skip, D-190): no further change.** Plan ATR% median 9.2%, so a
  3x-cost volatility gate removes 0.0% of the 73,814 round-10 plans (the 2,555 later plans have no ATR column; their stop distance is at least 3x cost too). The one design-chosen change (swing shorts off: no design-positive
  short state) is +30.8 pp in design and -43.4 pp in validation: do not wire. Plan confluence count shows no gradient in
  validation (-0.022R to +0.078R across met 0-6).
- **Listing Decay Short and Delisting Notice Short: no regime sizing can be chosen on design** (LDS design cells: bear 3,
  mixed 8, fast-bear 5 trades; DNS has none, notices start 2022). In-sample variants move validation by -7.1 to +1.2 pp on a
  +114 pp book: not worth a flag.

## Prereg, addenda, deviations
`PREREG.md` was written and hashed before any result. Addendum 1 (after the parent runs, before the versions it names)
fixed round 2: the ICT volatility multiples {6, 12, 20}, the v3 to v5 parents, the swing-plan shorts-off version, LDS/DNS
as "not choosable". 1b: the "best design state" rule. 1c: ICT time stops of 24 and 12 bars. `DEVIATIONS.md` lists six
notes (the screen that showed validation numbers beside the design choice of the 20x multiple; the 2x convention; spot bars for
daily rules; the data end 2026-10-31).

## Data, harness, proof
- Bars: `data/cache/binance_vision/perp_1h` (ICT; 565 coins that were in `perp_members_100.json` in some month; entry only in a
  member month) and `spot_1d` (daily rules; 534 coins from `pit_top100.json`, spot because the 2018-19 design bear episodes
  exist only there); funding from `funding/` and `funding_archive/`. Bar sanity (`out/sanity.json`): perp 1h 13.1M bars,
  11 flat, 0 zero opens, 0 zero-volume (`quote_volume > 0` kept), 0 bars with high below open/close, 276 short gaps in 2024
  (none over 2 days; a gap over 1 day splits a listing, as round 2); spot 1d 749k bars, 3 flat, 8 zero-volume dropped, 0 zero opens.
- Every trade is the official engine (`edgewise.backtest.engine.run`, `batch.stock_spec`, `batch.MODES` caps) through round 10's
  loaders (`existing_exec/lib.py` with its cut moved to 2026-11-01). `selftest.py`: the pipeline's trades equal a direct engine
  run (ICT BTC 1,414 trades, ICT SOL 1,172, Donchian v1 ETH 41, Crash Rebound SOL 13; R sums identical), a signal flag at 4
  random ICT bars is unchanged when the data is cut at the bar (0 mismatches over 200 bars before it), ATR% is prefix-stable.
  Gates mask the signal arrays before the engine runs. `dsl_check.py`: the DSL line for the Crash Rebound gate reproduces
  the engine mask on 40 coins (220 signals, 0 mismatching bars). `fast_bear(close)` in `src/edgewise/data/regime.py` equals the
  labels used here (round 14.5 `labels.csv` L3) on 3,360 days, 0 mismatches.
- Costs: fee 0.05% a side, slippage 2 bps BTC/ETH and 10 bps others, real funding for every stamp crossed (flat 0.01% / 8h
  for a trade before the coin's first funding stamp or with no file); 2x = `Costs.scaled(2)`, funding paid doubled, funding
  received unchanged. Both reported everywhere; the 2x mean is the 2x run's own trades.
- Labels: shared = `round14/regimes_crypto.csv`; fast-bear = BTC 30-day return < -15%; intraday bars read the last
  CLOSED UTC day before the bar opens, daily bars the bar's own day.
- Controls (3 seeds each, 1x): random = same coin, side, UTC hour and shared label per signal, same exits; shift = each signal
  moved 1-7 whole days. "Beats" = mean R above the control mean by 0.03R and above every seed.
- Swing plans, LDS, DNS: round 14.5's pools and `book.legs/summ` unchanged; its P1f reproduces to the cent (+38.76 / +114.11 pp).

## Every counted version (36)
Design = signal before 2023-01-01 (ICT) / 2022-01-01 (daily). Cells: trades, win% / break-even win%, mean R (2x mean R),
profit factor, b5 = day-clustered bootstrap 5th percentile of the mean. "post-filter" = the parent's trades kept by the
gate (valid when the gate removes under 5% of them; the engine run differs only by one-position interplay).
Ids: I = ICT, D = Donchian v1, E = Donchian v3, C = Crash Rebound v2, Q = Squeeze; r = regime gate, f = fast-bear gate.
Not counted (no-ops under the prereg's 5% rule): the 3x volatility gate on the four daily rules (0.0% removed), on swing plans
(0.0%), LDS (0 of 433) and DNS (0 of 149).


| id | strategy | change | how | design | validation | validation per year (trades, mean R) | note |
|---|---|---|---|---|---|---|---|
| I0 | ICT v2 managed | unchanged parent | engine | 43847 tr, 47.6%/52.8% win/BE, -0.098R (2x -0.219), PF 0.813, b5 -0.117 | 78205 tr, 46.8%/54.3% win/BE, -0.142R (2x -0.293), PF 0.741, b5 -0.155 | 2023: 20555, -0.187; 2024: 20667, -0.109; 2025: 20243, -0.123; 2026: 16740, -0.150 | 565 coins in the PIT top 100 over time |
| I1 | ICT v2 managed | G_reg (shared label) | no design-positive state: side off | 0 trades | 0 trades |  | design chose nothing |
| I2 | ICT v2 managed | G_fast (fast-bear) | no design-positive state: side off | 0 trades | 0 trades |  | design chose nothing |
| I4 | ICT v2 managed | G_tod (6h UTC blocks) | no design-positive state: side off | 0 trades | 0 trades |  | design chose nothing |
| I5 | ICT v2 managed | G_all | no design-positive state: side off | 0 trades | 0 trades |  | design chose nothing |
| I3 | ICT v2 managed | ATR% >= 3x round-trip cost | engine | 41402 tr, 47.6%/52.6% win/BE, -0.094R (2x -0.202), PF 0.82, b5 -0.114 | 68499 tr, 47.3%/53.6% win/BE, -0.120R (2x -0.241), PF 0.775, b5 -0.133 | 2023: 15833, -0.154; 2024: 19205, -0.095; 2025: 18848, -0.114; 2026: 14613, -0.123 | removes 10.8% of trades |
| I6a | ICT v2 managed | ATR% >= 6x cost (post-filter of parent trades) | post-filter | 23001 tr, 47.7%/52.1% win/BE, -0.081R (2x -0.156), PF 0.838 | 27919 tr, 47.9%/52.9% win/BE, -0.089R (2x -0.163), PF 0.818 | 2023: 4432, -0.137; 2024: 8767, -0.077; 2025: 8604, -0.084; 2026: 6116, -0.081 |  |
| I6b | ICT v2 managed | ATR% >= 12x cost (post-filter of parent trades) | post-filter | 3532 tr, 50.1%/51.3% win/BE, -0.021R (2x -0.069), PF 0.952 | 3348 tr, 49.2%/51.3% win/BE, -0.035R (2x -0.077), PF 0.919 | 2023: 235, +0.013; 2024: 700, -0.060; 2025: 1083, -0.027; 2026: 1330, -0.037 |  |
| I6c | ICT v2 managed | ATR% >= 20x cost (post-filter of parent trades) | post-filter | 378 tr, 56.6%/48.4% win/BE, +0.128R (2x +0.080), PF 1.393 | 687 tr, 51.1%/52.0% win/BE, -0.015R (2x -0.057), PF 0.963 | 2023: 19, +0.269; 2024: 46, -0.061; 2025: 193, +0.027; 2026: 429, -0.042 | I6c = engine run I6 |
| I6c-engine | ICT v2 managed | ATR% >= 20x cost | engine | 441 tr, 55.1%/48.5% win/BE, +0.102R (2x +0.056), PF 1.304, b5 -0.009 | 751 tr, 50.3%/51.9% win/BE, -0.025R (2x -0.065), PF 0.939, b5 -0.079 | 2023: 21, +0.163; 2024: 53, -0.048; 2025: 212, +0.012; 2026: 465, -0.048 | chosen on design among 6/12/20 |
| I8 | ICT v3 | unchanged parent | engine | 50476 tr, 28.9%/33.5% win/BE, -0.150R (2x -0.360), PF 0.809, b5 -0.177 | 90122 tr, 27.7%/34.8% win/BE, -0.231R (2x -0.503), PF 0.72, b5 -0.250 | 2023: 23941, -0.302; 2024: 24113, -0.192; 2025: 22794, -0.188; 2026: 19274, -0.245 |  |
| I9 | ICT v4 | unchanged parent | engine | 57873 tr, 46.2%/55.0% win/BE, -0.181R (2x -0.389), PF 0.701, b5 -0.199 | 103559 tr, 44.6%/56.9% win/BE, -0.253R (2x -0.523), PF 0.609, b5 -0.266 | 2023: 27454, -0.319; 2024: 27758, -0.210; 2025: 26070, -0.218; 2026: 22277, -0.264 |  |
| I10 | ICT v5 | unchanged parent | engine | 7996 tr, 47.6%/54.4% win/BE, -0.137R (2x -0.314), PF 0.763, b5 -0.175 | 14586 tr, 44.5%/56.8% win/BE, -0.247R (2x -0.470), PF 0.611, b5 -0.272 | 2023: 3765, -0.299; 2024: 3943, -0.187; 2025: 3739, -0.259; 2026: 3139, -0.246 |  |
| I11 | ICT v2 managed | time stop 24 bars (from 48) | engine | 51858 tr, 47.2%/52.6% win/BE, -0.095R (2x -0.216), PF 0.804, b5 -0.113 | 92501 tr, 45.8%/54.2% win/BE, -0.147R (2x -0.302), PF 0.714, b5 -0.159 | 2023: 24410, -0.189; 2024: 24510, -0.120; 2025: 23831, -0.128; 2026: 19750, -0.152 |  |
| I12 | ICT v2 managed | time stop 12 bars | engine | 59954 tr, 45.9%/53.2% win/BE, -0.110R (2x -0.233), PF 0.746, b5 -0.123 | 106537 tr, 44.6%/54.7% win/BE, -0.153R (2x -0.311), PF 0.667, b5 -0.163 | 2023: 28060, -0.187; 2024: 28378, -0.131; 2025: 27251, -0.138; 2026: 22848, -0.158 |  |
| I7 | ICT v5 | short in shared mixed only (the one design-positive cell) | engine | 723 tr, 52.4%/51.8% win/BE, +0.012R (2x -0.130), PF 1.023, b5 -0.176 | 1137 tr, 44.5%/57.2% win/BE, -0.256R (2x -0.500), PF 0.6, b5 -0.364 | 2023: 346, -0.359; 2024: 263, -0.088; 2025: 428, -0.309; 2026: 100, -0.116 |  |
| D0 | Donchian v1 | unchanged parent | engine | 904 tr, 42.9%/13.4% win/BE, +1.608R (2x +1.465), PF 4.845, b5 +1.245 | 1564 tr, 27.5%/27.3% win/BE, +0.006R (2x -0.055), PF 1.011, b5 -0.131 | 2022: 191, -0.561; 2023: 450, +0.345; 2024: 408, +0.221; 2025: 253, -0.384; 2026: 262, -0.123 |  |
| Dr | Donchian v1 | G_reg: keep ['bear', 'bull', 'mixed'] | post-filter | 901 tr, 42.8%/13.4% win/BE, +1.611R (2x +1.467), PF 4.85 | 1564 tr, 27.5%/27.3% win/BE, +0.006R (2x -0.055), PF 1.011 | 2022: 191, -0.561; 2023: 450, +0.345; 2024: 408, +0.221; 2025: 253, -0.384; 2026: 262, -0.123 | removes 0.1% of parent trades (no-op under the 5% rule) |
| Df | Donchian v1 | G_fast: keep [0] | post-filter | 878 tr, 43.3%/13.3% win/BE, +1.663R (2x +1.517), PF 4.985 | 1520 tr, 27.8%/27.3% win/BE, +0.015R (2x -0.046), PF 1.029 | 2022: 171, -0.600; 2023: 450, +0.345; 2024: 407, +0.220; 2025: 246, -0.382; 2026: 246, -0.101 | removes 2.8% of parent trades (no-op under the 5% rule) |
| E0 | Donchian v3 | unchanged parent | engine | 1127 tr, 25.1%/9.3% win/BE, +1.651R (2x +1.481), PF 3.257, b5 +1.075 | 1329 tr, 21.5%/19.2% win/BE, +0.116R (2x +0.011), PF 1.154, b5 -0.133 | 2023: 477, +0.328; 2024: 466, +0.203; 2025: 251, -0.479; 2026: 135, +0.172 |  |
| Er | Donchian v3 | G_reg: keep ['bull', 'mixed'] | post-filter | 1127 tr, 25.1%/9.3% win/BE, +1.651R (2x +1.481), PF 3.257 | 1329 tr, 21.5%/19.2% win/BE, +0.116R (2x +0.011), PF 1.154 | 2023: 477, +0.328; 2024: 466, +0.203; 2025: 251, -0.479; 2026: 135, +0.172 | removes 0.0% of parent trades (no-op under the 5% rule) |
| Ef | Donchian v3 | G_fast: keep [0] | post-filter | 1123 tr, 25.2%/9.3% win/BE, +1.661R (2x +1.490), PF 3.273 | 1327 tr, 21.6%/19.2% win/BE, +0.118R (2x +0.012), PF 1.156 | 2023: 477, +0.328; 2024: 466, +0.203; 2025: 249, -0.474; 2026: 135, +0.172 | removes 0.2% of parent trades (no-op under the 5% rule) |
| C0 | Crash Rebound v2 | unchanged parent | engine | 372 tr, 58.3%/50.6% win/BE, +0.121R (2x +0.097), PF 1.37, b5 -0.135 | 587 tr, 68.3%/41.9% win/BE, +0.405R (2x +0.379), PF 2.994, b5 +0.224 | 2022: 190, +0.454; 2023: 79, +0.591; 2024: 166, +0.595; 2025: 112, +0.019; 2026: 40, +0.091 |  |
| C1 | Crash Rebound v2 | G_reg: states ['bear', 'mixed'] only (bull off) | engine | 215 tr, 74.9%/50.2% win/BE, +0.360R (2x +0.338), PF 2.963, b5 +0.039 | 351 tr, 71.5%/44.9% win/BE, +0.466R (2x +0.436), PF 3.083, b5 +0.185 | 2022: 190, +0.454; 2023: 23, +0.169; 2024: 75, +0.866; 2025: 25, +0.117; 2026: 38, +0.149 | removes 42.8% of parent trades |
| Cf | Crash Rebound v2 | G_fast: keep [0, 1] | post-filter | 372 tr, 58.3%/50.6% win/BE, +0.121R (2x +0.097), PF 1.37 | 587 tr, 68.3%/41.9% win/BE, +0.405R (2x +0.379), PF 2.994 | 2022: 190, +0.454; 2023: 79, +0.591; 2024: 166, +0.595; 2025: 112, +0.019; 2026: 40, +0.091 | removes 0.0% of parent trades (no-op under the 5% rule) |
| Q0 | Squeeze | unchanged parent | engine | 744 tr, 35.1%/12.1% win/BE, +1.619R (2x +1.479), PF 3.94, b5 +1.042 | 906 tr, 29.1%/25.3% win/BE, +0.119R (2x +0.043), PF 1.213, b5 -0.122 | 2023: 311, +0.333; 2024: 304, +0.121; 2025: 199, -0.228; 2026: 92, +0.137 |  |
| Qr | Squeeze | G_reg: keep ['bull', 'mixed'] | post-filter | 744 tr, 35.1%/12.1% win/BE, +1.619R (2x +1.479), PF 3.94 | 906 tr, 29.1%/25.3% win/BE, +0.119R (2x +0.043), PF 1.213 | 2023: 311, +0.333; 2024: 304, +0.121; 2025: 199, -0.228; 2026: 92, +0.137 | removes 0.0% of parent trades (no-op under the 5% rule) |
| Qf | Squeeze | G_fast: keep [0] | post-filter | 742 tr, 35.2%/12.1% win/BE, +1.626R (2x +1.486), PF 3.959 | 903 tr, 29.2%/25.3% win/BE, +0.122R (2x +0.046), PF 1.22 | 2023: 311, +0.333; 2024: 304, +0.121; 2025: 196, -0.216; 2026: 92, +0.137 | removes 0.3% of parent trades (no-op under the 5% rule) |
| D3 | Donchian v1 | best design state only (bull) | post-filter | 595 tr, 41.3%/11.3% win/BE, +2.023R (2x +1.849), PF 5.524 | 808 tr, 25.4%/26.1% win/BE, -0.019R (2x -0.091), PF 0.964 | 2023: 262, -0.205; 2024: 313, +0.376; 2025: 172, -0.321; 2026: 61, -0.401 |  |
| E3 | Donchian v3 | best design state only (bull) | post-filter | 747 tr, 26.8%/8.0% win/BE, +2.387R (2x +2.168), PF 4.197 | 928 tr, 18.1%/19.7% win/BE, -0.078R (2x -0.166), PF 0.903 | 2023: 303, -0.255; 2024: 384, +0.285; 2025: 175, -0.384; 2026: 66, -0.569 |  |
| C2 | Crash Rebound v2 | best design state only (mixed) | engine | 125 tr, 80.8%/44.9% win/BE, +0.400R (2x +0.379), PF 5.167, b5 +0.169 | 118 tr, 77.1%/42.4% win/BE, +0.584R (2x +0.560), PF 4.574, b5 -0.053 | 2022: 1, -1.043; 2023: 23, +0.169; 2024: 75, +0.866; 2025: 19, +0.061 |  |
| Q3 | Squeeze | best design state only (bull) | post-filter | 555 tr, 38.6%/10.9% win/BE, +2.141R (2x +1.977), PF 5.144 | 636 tr, 24.4%/25.3% win/BE, -0.029R (2x -0.110), PF 0.952 | 2023: 208, -0.229; 2024: 245, +0.349; 2025: 140, -0.273; 2026: 43, -0.427 |  |

Version count: ICT 15 (I0 parent, I1 G_reg, I2 G_fast, I3 vol 3x, I4 G_tod, I5 G_all, I6a/b/c vol 6x/12x/20x, I7 v5 short mixed,
I8/I9/I10 v3/v4/v5 parents, I11/I12 time stops) + daily 16 (D0 Dr Df D3, E0 Er Ef E3, C0 C1 Cf C2, Q0 Qr Qf Q3) + book 5 (S0, S2, L1a, L1b,
N1) = 36. Finalists 0. I1, I2, I4, I5 are empty: the design chose no state, so the side is off and the version has no trades
(counted anyway). I6c and "I6c-engine" are one version (the post-filter that chose it and its engine run).

## ICT Sweep CISD POI v2 managed (1h, both sides, 565 coins)
Parent: `strategies/ict-sweep-cisd-poi-v2.yaml` unchanged (market entry at the next open, half off and break-even at +1R,
2.5R target, 48-bar time stop). The Screener scans more coins than the PIT top 100 (all of them), so its live rows pay
more cost than this universe does.

Cells (mean R, design / validation; trades in `out/cells-ICT-p0.md`):

| state | long | short |
|---|---|---|
| shared bear | -0.162 / -0.163 | -0.061 / -0.159 |
| shared bull | -0.068 / -0.211 | -0.090 / -0.057 |
| shared mixed | -0.172 / -0.095 | -0.058 / -0.167 |
| fast-bear off | -0.126 / -0.186 | -0.060 / -0.100 |
| fast-bear ON | -0.129 / -0.116 | -0.109 / -0.106 |
| UTC 00-06 | -0.113 / -0.162 | -0.114 / -0.101 |
| UTC 06-12 | -0.157 / -0.178 | -0.066 / -0.076 |
| UTC 12-18 | -0.114 / -0.223 | -0.021 / -0.122 |
| UTC 18-24 | -0.122 / -0.149 | -0.103 / -0.095 |

Per year (mean R, trades): 2020 -0.107 (5,699), 2021 -0.075 (18,653), 2022 -0.118 (19,495), 2023 -0.187 (20,555),
2024 -0.109 (20,667), 2025 -0.123 (20,243), 2026 -0.150 (16,740). No year is positive. By volatility (signal-bar ATR% over the
round-trip cost; design / validation mean R): under 3x -0.171 / -0.284, 3-5x -0.104 / -0.157, 5-8x -0.105 / -0.108, 8-12x
-0.088 / -0.077, 12-20x -0.040 / -0.040, over 20x +0.128 (378 trades) / -0.015 (687). The gradient is real in both halves, but even
the top bucket is not positive out of sample. Cost drag: the 2x run is 0.121R (design) and 0.151R (validation) a trade worse
than the 1x run, so before costs the rule is +0.02R / +0.01R.

Controls (mean R at 1x, design / validation): the rule -0.098 / -0.142, random entries -0.168 / -0.220 (best seed
-0.164 / -0.218), shifted signals -0.191 / -0.234. It beats both by more than the margin and still loses, which is the
Table A/F4 shape: a small real trigger below the cost of trading it.

Versions I3, I6, I7, I11, I12 and the v3/v4/v5 parents: see the table. v3 -0.150 / -0.231R (win 29%, break-even 33.5%), v4
-0.181 / -0.253R, v5 -0.137 / -0.247R; v5's only design-positive cell (short, mixed: +0.008R, 715 trades) loses -0.256R in
validation (1,137 trades, I7). Time stops barely move it (24 bars -0.095 / -0.147R, 12 bars -0.110 / -0.153R).

Spent levers for this rule (ledger numbers, not re-run): sniper limit entry 0.5 x 3 bars lost more than market (549 trades
-355.3R vs 928 trades -224.2R, A68); stop-order entry, ATR trail, take-early, loss-side exit all near -0.25R on v5 (A64);
managed exits raised the win rate and not the result (A25, A40); 57,800 searched versions found none above random (A40).

Paper-route verdict: none of I0..I12 passes (I6c: design b5 -0.009, validation -0.025R; I3: design -0.094R).

## Daily rules (spot daily, PIT top 100, design before 2022-01-01)
Mean R by state (design n / validation n):

| rule | bear | bull | mixed | fast-bear off | fast-bear ON |
|---|---|---|---|---|---|
| Donchian v1 | +1.439 (160) / -0.185 (430) | +2.023 (595) / -0.019 (808) | +0.122 (146) / +0.319 (326) | +1.663 (878) / +0.015 (1,520) | -0.253 (26) / -0.333 (44) |
| Donchian v3 | none (BTC filter) | +2.387 (747) / -0.078 (928) | +0.205 (380) / +0.565 (401) | +1.661 (1,123) / +0.118 (1,327) | -1.02 (4) / -1.01 (2) |
| Squeeze | none | +2.141 (555) / -0.029 (636) | +0.088 (189) / +0.468 (270) | +1.626 (742) / +0.122 (903) | -1.01 (2) / -1.03 (3) |
| Crash Rebound v2 | +0.306 (90) / +0.407 (233) | -0.134 (171) / +0.313 (236) | +0.385 (108) / +0.584 (118) | +0.179 (181) / +0.293 (359) | +0.065 (191) / +0.580 (228) |

Reading: the trend rules' design numbers are the 2020-21 bull (+2R); in validation the bull state is about 0 and "mixed" (BTC
between its SMA50 and SMA200, early recovery) carries all three rules' profit. That pattern shows in three related rules that
share most of their entries, so it is one observation, and it was read on validation: in-sample, not proposed, to be watched
only. Per year (v3): 2023 +0.328R, 2024 +0.203R, 2025 -0.479R, 2026 +0.172R (2022 has no trades: BTC under its SMA200). Squeeze:
2023 +0.333, 2024 +0.121, 2025 -0.228, 2026 +0.137.

Controls (mean R, design / validation): Donchian v1 +1.608 / +0.006 vs random +0.824 / -0.012 and shift +1.419 / -0.027; v3
+1.651 / +0.116 vs +1.428 / -0.038 and +1.790 / -0.044 (does not beat the shift control in design); Squeeze +1.619 / +0.119 vs
+0.683 / -0.043 and +1.198 / +0.005; Crash Rebound +0.121 / +0.405 vs +0.010 / -0.106 and +0.116 / +0.201.

Crash Rebound v2 in detail (parent C0, children C1 bear+mixed, C2 mixed, chosen by the two design rules):
- C0 per year: 2018 -0.685 (21), 2019 -0.174 (81), 2020 +0.070 (110), 2021 +0.410 (160), 2022 +0.454 (190), 2023 +0.591 (79),
  2024 +0.595 (166), 2025 +0.019 (112), 2026 +0.091 (40). Entry days in validation: 81; top 10 days 314 trades, 252.5R of 237.5R.
- C1: validation 351 trades on 43 entry days, top 10 days 264 trades 201.9R of 163.7R; per year 2022 +0.454 (190), 2023 +0.169 (23),
  2024 +0.866 (75), 2025 +0.117 (25), 2026 +0.149 (38). Pass items failed: design beats shift control, validation ex best.
- C2 (mixed only): design 125 trades +0.400R (b5 +0.169), validation 118 trades +0.584R (b5 -0.053, ex best -1.02R, 75 of the
  118 trades in 2024). Fails the same two items.
- The shift control earning +0.22R (C1 design) and +0.24R (C1 validation) says the edge is "long coins in the days after a
  crash in a bear or mixed market", not the exact entry day.
- D-150's grade F on all perps and its -5.1% PIT-top-100 demo over 2024-07..2026-11 do not conflict with this +0.405R: 2022-2024 were strong, 2025-26 are flat.

Spent levers (ledger numbers): Crash Rebound on 1h bars +0.606R validation but worse in train, t 1.27, -0.219R without best
5 days (A64); managed exits Crash Rebound base 61.8% +9.0% -> runner 64.3% +14.1%, holdout "slightly worse on unseen data" (A25);
sniper limits fail on 4 of 5 (A68); Donchian v7 buy-stop -0.006R an order, Squeeze stop entry -0.054R an order (A64); Donchian v3
managed exits cut the demo return +450% -> +115% (A25).

## Swing limit plans, LDS, DNS (round 14.5 pools, % of the 100,000 demo, no compounding)
Design = decisions 2020-01..2021-12, validation 2022-01..2026-12-11. P0 is the book before D-190; S0 is the live book now.

| policy | window | total 1x / 2x % | max DD 1x / 2x | swing % (fills, R) | LDS % (n, R) | DNS % (n, R) |
|---|---|---|---|---|---|---|
| S0 (P1f: swing long off in fast-bear, short on) | design | +38.76 / +28.19 | 8.12 / 9.02 | +26.14 (975.1, 0.089) | +12.62 (62.0, 0.204) | +0.00 (0.0, None) |
| S0 (P1f: swing long off in fast-bear, short on) | validation | +114.11 / +63.31 | 9.14 / 12.89 | -1.41 (2602.6, -0.002) | +79.54 (371.0, 0.214) | +35.99 (151.0, 0.953) |
| S0 (P1f: swing long off in fast-bear, short on) | 2026-12 live | -1.35 / -1.52 | 1.60 / 1.73 | -0.74 (9.5, -0.259) | +0.00 (0.0, None) | -0.61 (2.0, -1.225) |
| P0 (before D-190) | design | +34.59 / +23.93 | 6.51 / 8.26 | +21.97 (981.2, 0.075) | +12.62 (62.0, 0.204) | +0.00 (0.0, None) |
| P0 (before D-190) | validation | +107.18 / +57.47 | 9.14 / 12.12 | -8.35 (2624.7, -0.011) | +79.54 (371.0, 0.214) | +35.99 (151.0, 0.953) |
| P0 (before D-190) | 2026-12 live | -1.03 / -1.18 | 1.12 / 1.24 | -0.42 (10.8, -0.128) | +0.00 (0.0, None) | -0.61 (2.0, -1.225) |
| S2 swing shorts off (design: no short state positive) | design | +69.57 / +58.40 | 7.00 / 7.36 | +56.95 (743.7, 0.255) | +12.62 (62.0, 0.204) | +0.00 (0.0, None) |
| S2 swing shorts off (design: no short state positive) | validation | +70.70 / +24.85 | 16.35 / 19.35 | -44.83 (2311.5, -0.065) | +79.54 (371.0, 0.214) | +35.99 (151.0, 0.953) |
| S2 swing shorts off (design: no short state positive) | 2026-12 live | -0.61 / -0.73 | 0.61 / 0.73 | +0.00 (0.0, None) | +0.00 (0.0, None) | -0.61 (2.0, -1.225) |
| L1a LDS 0.5% unless shared bull [in-sample] | design | +38.24 / +28.61 | 8.12 / 9.02 | +26.14 (975.1, 0.089) | +12.10 (62.0, 0.214) | +0.00 (0.0, None) |
| L1a LDS 0.5% unless shared bull [in-sample] | validation | +107.06 / +62.20 | 9.14 / 14.99 | -1.41 (2602.6, -0.002) | +72.48 (371.0, 0.244) | +35.99 (151.0, 0.953) |
| L1a LDS 0.5% unless shared bull [in-sample] | 2026-12 live | -1.35 / -1.52 | 1.60 / 1.73 | -0.74 (9.5, -0.259) | +0.00 (0.0, None) | -0.61 (2.0, -1.225) |
| L1b LDS 0.5% in fast-bear [in-sample] | design | +37.93 / +27.41 | 8.12 / 9.02 | +26.14 (975.1, 0.089) | +11.79 (62.0, 0.198) | +0.00 (0.0, None) |
| L1b LDS 0.5% in fast-bear [in-sample] | validation | +115.03 / +64.73 | 9.14 / 13.71 | -1.41 (2602.6, -0.002) | +80.45 (371.0, 0.225) | +35.99 (151.0, 0.953) |
| L1b LDS 0.5% in fast-bear [in-sample] | 2026-12 live | -1.35 / -1.52 | 1.60 / 1.73 | -0.74 (9.5, -0.259) | +0.00 (0.0, None) | -0.61 (2.0, -1.225) |
| N1 DNS off in shared mixed [in-sample] | design | +38.76 / +28.19 | 8.12 / 9.02 | +26.14 (975.1, 0.089) | +12.62 (62.0, 0.204) | +0.00 (0.0, None) |
| N1 DNS off in shared mixed [in-sample] | validation | +115.28 / +65.46 | 9.14 / 12.89 | -1.41 (2602.6, -0.002) | +79.54 (371.0, 0.214) | +37.16 (140.0, 1.062) |
| N1 DNS off in shared mixed [in-sample] | 2026-12 live | -1.35 / -1.52 | 1.60 / 1.73 | -0.74 (9.5, -0.259) | +0.00 (0.0, None) | -0.61 (2.0, -1.225) |

Cells that chose S2 (filled swing plans, mean R design n / validation n): longs bear +0.701 (430) / -0.041 (5,114), bull
+0.222 (2,995) / -0.057 (7,830), mixed +0.093 (733) / +0.121 (2,012); shorts bear -0.476 (515) / -0.038 (5,209), bull -0.028 (1,877) /
+0.170 (5,851), mixed -0.040 (650) / +0.035 (2,035). Fast-bear: longs off +0.277 / -0.017, ON -0.027 / -0.148; shorts off -0.157 /
+0.057, ON +0.158 / +0.113. Design cannot pick a short state (none positive), validation says shorts are the better side: the
design is one bull run. LDS cells (design / validation mean R, n): bear +0.252 (3) / +0.107 (80), bull +0.227 (51) / +0.292
(224), mixed +0.035 (8) / +0.083 (67), fast-bear off +0.192 (57) / +0.236 (345), ON +0.332 (5) / -0.070 (26). DNS (validation
only): bear +0.906 (91), bull +1.351 (49), mixed -0.425 (11); fast-bear off +1.126 (126), ON +0.084 (25).
Plan confluence count (validation mean R by met 0..6): +0.078, -0.006, +0.041, +0.013, +0.011, -0.022, +0.021: the bot's
score ranking has no gradient to exploit.
Spent levers: early exits on swing and intraday plans (D-182 `early_exits`, about 20 versions A1..G1 plus one combo: none passed; B1
stale exit runs on paper); the entry is already a limit plan (round 14.5 DEVIATIONS 3: any market-entry comparison must use every plan).

## Monte Carlo (5,000 day-clustered draws of the whole-window 1x trade list; R x risk %)
| version | mean R 5/50/95 | total R 5/50/95 | max DD R 5/50/95 (x0.25 = % at 0.25% risk) | chance of -5R before +5R |
|---|---|---|---|---|
| C0 Crash Rebound v2 | +0.145 / +0.291 / +0.429 | +118 / +278 / +463 | 15.9 / 28.3 / 53.3 | 0.39 |
| C1 bear + mixed | +0.231 / +0.423 / +0.572 | +97 / +238 / +404 | 9.4 / 17.0 / 32.7 | 0.33 |
| I6 ICT v2, ATR% >= 20x | -0.036 / +0.019 / +0.081 | -42 / +23 / +100 | 18.0 / 33.2 / 66.8 | 0.51 |
(run for the best-looking children, none is proposed; the chance is over random day orders.)

## Demo account (100,000 USDT, validation window only, parent beside the changed version)
Paper rule = D-108 (one position per coin, no portfolio limits, equity compounding on realised P&L, same-time entries in random
order). Limits = `config/risk.yaml`: open risk <= 5%, no new trade after a 3% loss on the UTC day, position value <= 20% of
equity, new entries halted 7 days after a 15% drawdown. Whole-window readings (which include 2018-2021) are in
`out/block-*.md`; they are dominated by the 2020-21 bull. Clustered entries make the 1% paper-rule reading
unrealistic (dozens of positions at once); read the limits columns.

| version | window | paper rule 1% 1x / 2x | paper rule 0.25% 1x / 2x | risk.yaml limits 1% 1x / 2x | limits 0.25% 1x / 2x | trades taken (limits 1%) |
|---|---|---|---|---|---|---|
| C0 parent | validation | +624.0% (DD -16.2) / +535.7% (DD -16.6) | +75.9% (DD -4.3) / +69.6% (DD -4.4) | +13.1% (DD -9.8) / +9.5% (DD -10.9) | +27.6% (DD -4.3) / +25.0% (DD -4.4) | 149 of 587 |
| C1 bear+mixed | validation | +280.4% (DD -16.2) / +247.6% (DD -16.6) | +47.2% (DD -4.3) / +43.5% (DD -4.4) | +4.5% (DD -7.8) / +2.5% (DD -8.6) | +18.6% (DD -4.3) / +16.4% (DD -4.4) | 79 of 351 |
| C2 mixed | validation | +75.8% (DD -6.6) / +71.7% (DD -6.8) | +17.7% (DD -1.8) / +16.9% (DD -1.8) | +4.8% (DD -5.0) / +4.0% (DD -5.1) | +8.2% (DD -1.8) / +7.8% (DD -1.8) | 28 of 118 |
| D0 | validation | -86.3% (DD -90.5) / -92.8% (DD -94.9) | -14.8% (DD -37.6) / -30.4% (DD -41.6) | -22.6% (DD -30.3) / -29.5% (DD -33.4) | -8.1% (DD -20.2) / -14.4% (DD -23.1) | 271 of 1564 |
| E0 | validation | -39.4% (DD -90.1) / -72.5% (DD -91.5) | +18.4% (DD -40.2) / -10.7% (DD -42.8) | +23.3% (DD -26.8) / +13.0% (DD -29.5) | +28.7% (DD -22.3) / +16.6% (DD -22.7) | 218 of 1329 |
| Q0 | validation | -39.3% (DD -78.9) / -62.9% (DD -82.4) | +15.2% (DD -28.2) / -0.8% (DD -31.2) | -34.6% (DD -38.6) / -32.8% (DD -36.1) | +23.1% (DD -13.2) / +12.6% (DD -14.4) | 156 of 906 |
| I0 parent | validation | -100.0% (DD -100.0) / -100.0% (DD -100.0) | -100.0% (DD -100.0) / -100.0% (DD -100.0) | -99.9% (DD -99.9) / -100.0% (DD -100.0) | -99.9% (DD -99.9) / -100.0% (DD -100.0) | 13334 of 78205 |
| I3 vol 3x | validation | -100.0% (DD -100.0) / -100.0% (DD -100.0) | -100.0% (DD -100.0) / -100.0% (DD -100.0) | -99.8% (DD -99.8) / -100.0% (DD -100.0) | -99.8% (DD -99.8) / -100.0% (DD -100.0) | 11774 of 68499 |
| I6 vol 20x | validation | -19.8% (DD -27.3) / -40.5% (DD -45.2) | -4.8% (DD -7.2) / -11.7% (DD -13.5) | -20.6% (DD -30.1) / -39.7% (DD -44.7) | -5.0% (DD -7.3) / -11.8% (DD -13.6) | 678 of 751 |

Read: gating Crash Rebound to bear + mixed raises the mean R and lowers the account (limits, 0.25%: +27.6% -> +18.6%; 1%: +13.1%
-> +4.5%), because the bull trades (+0.313R in validation) were profitable; the three trend rules at 1% with limits are
-22.6% (v1), +23.3% (v3), -34.6% (Squeeze) and 2x costs cut v3 to +13.0%; ICT at any risk is ruin (-99.9% to -100%), and its
best volatility version I6 is -20.6% at 1% with limits. The swing/LDS/DNS book is in the table above.

## Finalists and the paper-route rule
None. Items failed: C1 (design: beats shift control; validation: ex best 3 coins + 10 days), C2 (same two, plus b5), C0
(design b5, beats shift; validation ex best), Squeeze (validation ex best only), v3 (design shift, validation ex best), v1
(five), ICT I3 and I6 (design mean/b5/PF/2x; validation mean, 2x, PF, ex best, beats random, years). The "without best 3 coins and
best 10 days" item is severe for rules that fire on market-wide event days (C1 has 43 validation entry days); it was not loosened.

## Could not test
- The live stretch 2026-11-01..12-11 for the daily and hourly runs (bars end 2026-10-31); only the swing/LDS/DNS book reads it.
- The Screener's wider universe (all Binance + Bybit coins, memecoin cost of 100 bps a side): the PIT top 100 pays less cost.
- A maker fee on limit entries (0.02%): no limit entry was run (A68 numbers cited); a fee saving of 0.03% a trade is 0.01R.
- Donchian v7 (v3 plus a 1h confirmation; round 10 measured its entries), ICT on 15m/4h, other intraday rules (not "existing
  crypto strategies" of this brief), hour-of-day gates for daily rules (not applicable), the bot's own pick among the 15 best
  offers (the score is not stored), intraday limit plans (off since D-175), LDS/DNS regime sizing on design data (cells too small).
- Validation windows 2022-2026 were read by earlier rounds for the same families (D-150 holdout 2024-07..2026-11 for Crash
  Rebound; rounds 6 and 10 for ICT): there is no clean holdout; the forward test is the held-back test.

## Faults and notes found
1. Round 10's `lib.funding_r` returns 0 funding for a trade that starts before the coin's first funding stamp when the coin
   has a funding file (all 2018-2019 spot-era trades): it flatters longs. Here those trades pay the flat 0.01% / 8h (round 2's convention).
2. Round 10's `lib.demo` orders same-time entries by coin (trade index); with clustered crash-day entries and any position or risk
   cap that favours alphabetical coins. Here the order is random (9 seeds, median reported; spread in `block-*.md`).
3. BRIEF and round 14.5's changes.md call `fast_bear(market)`; in the current tree `src/edgewise/data/regime.py` defines
   `fast_bear(close: pd.Series)` and `fast_bear_now(market)`, and `fast_bear("crypto")` raises `AttributeError: 'str' object has
   no attribute 'shift'`. The bot uses `fast_bear_now`, so nothing live breaks; scripts written to the old call would.
4. `scan.WATCH_EVIDENCE["swing"]` says Crash Rebound v2 "grades F on all Binance perps" without saying it earned +0.405R across
   2022-2026 on the PIT top 100 and was flat in 2025-26. Accurate for the holdout it names, easy to over-read either way.
5. Perp 1h cache: 276 gaps of a few hours in 2024 (none over 2 days); spot 1d: 8 zero-volume bars (dropped) and 3 flat bars.
6. The paper book's ICT rows carry the strategy name "ICT Sweep CISD POI" with `spec: strategies/ict-sweep-cisd-poi.yaml`, a file
   that no longer exists (only v2..v5); the 44 paper trades cannot be matched to one version.
