# Round 17, listing: final read of Crypto Listing Decay Short (X2)

## Verdict
**No. p5d is not better than v0 on the sealed window** (entries 2024-07-01 to 2026-11-30, 0.25% risk, 1x costs):
v0 +7.72%/yr, max drawdown 3.48%, mean +0.197R, 426 trades; p5d +7.47%/yr, drawdown 4.14%, mean +0.202R, 410 trades.
The frozen rule needed +5% relative return with drawdown not worse. The five tuning passes did not carry over.
The strategy itself held: every paper-route item and every grade-B gate in validate.py is true (computed on p5d;
v0's figures are as good or better). Keep v0's exits. Round 7 had already seen v0 on about this window
(+0.201R, 239 trades, narrower universe), so v0's read is not fresh evidence.

## Audit before the read
- Candidate files written before their results (UTC): p1 18:41:29 < 18:44:34; p2 18:49:40 < 18:53:20;
  p3 18:56:05 < 18:56:24; p4 18:59:15 < 19:10:53; p5 19:22:26 < 19:28:45. PASSES.md is one appended file, so its own
  timestamps are self-declared; the cands/*.json file times are the evidence.
- 20% trade rule kept at every counted pass; v5 against v0: choose -4%, check -7%.
- 30 versions: v0 + 29 run. X2-p5f was listed, then withdrawn before it ran.
- validate.py does what PHASE2.md says. Gaps: random control matches coin + regime, not month (month control added);
  its regime label is one day staler than in the tables (same on both sides of the match).
- Design reproduced exactly: v0 choose +0.280R/131, check +0.282R/173; p5d choose +0.332R/126, check +0.373R/161.
  Note p5d's check drawdown (3.73) was already worse than v0's (3.00).
- Truncation causality: 0 mismatches in 20 signals, v0 and p5d, design and sealed.

## Sealed window (v1 = v2 = v3)
| | v0 | v1-v3 | v4 | v5 = p5d |
|---|---|---|---|---|
| trades (a year) | 426 (176) | 426 (176) | 410 (170) | 410 (170) |
| mean R, 1x / 2x | .197 / .163 | .197 / .163 | .205 / .171 | .202 / .175 |
| win / break-even, 1x | 61.7 / 51.5% | 61.7 / 51.5% | 55.9 / 45.3% | 55.6 / 46.3% |
| win / break-even, 2x | 61.0 / 52.7% | 61.0 / 52.7% | 55.4 / 46.6% | 55.6 / 47.5% |
| profit factor, 1x / 2x | 1.52 / 1.41 | 1.52 / 1.41 | 1.53 / 1.42 | 1.46 / 1.39 |
| day-clustered 5th pct mean R | .114 | .114 | .114 | .102 |
| without best 3 coins / best 10 days | .177 / .124 | .177 / .124 | .185 / .132 | .179 / .121 |
| 0.25% 1x: %/yr, dd | 7.72, 3.48 | 7.66, 3.01 | 7.54, 3.41 | 7.47, 4.14 |
| 0.25% 2x | 5.98, 4.55 | 5.65, 4.11 | 5.71, 4.40 | 5.89, 4.86 |
| 1% 1x | 15.62, 6.69 | 15.79, 6.16 | 8.82, 9.15 | 8.21, 10.66 |
| 1% 2x | 10.27, 8.68 | 9.64, 7.36 | 6.29, 9.42 | 6.55, 10.93 |

No run halted. At 1% the 5% open-risk cap takes only 153-175 of 410-426 trades, so 1% figures depend on which trades
get in. Drawdown is on closed trades only (open losses not marked).

### Mean R by group, 1x (n)
| | v0 | v5 |
|---|---|---|
| 2024 H2 | .079 (136), 2x .019 | .059 (129), 2x .026 |
| 2025 | .245 (225), 2x .220 | .258 (218), 2x .232 |
| 2026 to Nov | .280 (65), 2x .265 | .298 (63), 2x .281 |
| Binance | .178 (241) | .214 (234) |
| Bybit-only | .222 (185) | .185 (176) |
| tier 1-40 | .391 (16) | .394 (15) |
| tier 41-100 | .045 (36) | -.050 (35) |
| tier 101-250 | .069 (28) | .308 (27) |
| tier 251+ | .297 (19) | .449 (18) |
| no rank yet (new) | .210 (327) | .197 (315) |
| bull / mixed / bear | .318 / .049 / .041 | .327 / .033 / .041 |

### Controls, mean R (10 seeds; mean, max, seeds beaten)
| control | v0 (.197) | v5 (.202) |
|---|---|---|
| random day, same coin and regime | .105, .213, 9/10 | .141, .261, 8/10 |
| signal shifted 1-7 days | .141, .182, 10/10 | .166, .195, 10/10 |
| random day, same coin and month | .124, .166, 10/10 | .144, .200, 10/10 |

Read: half to four fifths of the result is what shorting these coins on other days also earned; the age-and-down-day
timing adds about +0.04 to +0.09R. The same-month control is biased by construction (known trap), so read it loosely.

## Exploratory only: BTC hedge, design window (before 2024-07-01), no sealed read
Equal-dollar BTC long per short, daily closes, taker 0.05% + 2 bps a side, real funding.
| | return %/yr, dd (0.25%) | ret/dd 0.25% | ret/dd 1% | daily marked: total R / max dd R |
|---|---|---|---|---|
| v0 short | 4.74, 2.88 | 1.64 | 1.48 | 85.5 / 18.5 = 4.6 |
| v0 hedged | 5.95, 2.69 | 2.22 | 2.63 | 106.2 / 13.0 = 8.1 |
| v5 short | 6.32, 3.69 | 1.71 | 2.56 | 114.5 / 18.6 = 6.2 |
| v5 hedged | 7.08, 3.52 | 2.01 | 3.78 | 126.7 / 13.8 = 9.2 |
| v0 hedged, 2x | 5.19, 2.82 | 1.84 (short 1.40) | 1.71 (0.73) | 6.8 (4.0) |
| v5 hedged, 2x | 6.06, 3.67 | 1.65 (short 1.44) | 3.03 (1.98) | 7.5 (5.2) |
Yes, on design the hedge raised return per unit of drawdown in every cell. It is a single, unfrozen measurement,
unconfirmed; it needs a forward test, since the sealed window is now spent for this rule family.

## Versions, deflated Sharpe
30 versions in round 16; no new version here (hedge: one exploratory measurement). DSR of p5d on choose = 0.99 (N=30),
weak evidence because the 29 candidates are near copies of each other.

## Not tested / limits
- Coin class (slippage) is a 2026 CoinGecko snapshot; "Bybit-only" is known with hindsight; dead Bybit coins missing.
- 77% of trades are on coins with no liquidity rank yet (under 15 traded days before the month began), where 10 bps slippage may be too low. No order book data.
- Borrow limits, max position size and auto-deleveraging on new perps not modelled.
- Engine reconciliation (round 16 prove_x2) not re-run; p5d was never run through the official engine.
- X1 (noise band) untouched and unread.

## Files (this folder)
FREEZE.md, final.py, out/final.json, out/final_v*.parquet, out/design_v*.parquet, out/hedge_design.csv,
design.py, check.py, freeze.py; copies of round16 modules (core.py: 2 workers, seal switch, month control; x2.py:
records the half-off day; validate.py: month control). round16/ untouched.
