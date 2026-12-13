# Round 15 W4: changes for the lead (existing crypto strategies)

Evidence: `report.md`; every table in `out/` (`versions.md`, `cells-*.md`, `block-*.md`, `book15.md`, `demo_validation.md`).
36 versions counted, 0 finalists: no change passes the paper-route rule, so there is **no behaviour change to wire**.
What follows is (A) three optional documentation edits that put the new numbers where a reader looks, (B) one verified DSL
line for a regime-filtered child that does NOT pass (so it stays unwired), (C) the measured "do not wire" list.

## A. Optional documentation edits (no trading effect)

### A1. `src/edgewise/screener/scan.py`, `WATCH_EVIDENCE` (the text the watch-only rows show)
Measured: ICT Sweep CISD POI v2 on 565 point-in-time top-100 perps (122,052 trades 2020-09..2026-10-31, costs and real
funding): design (to 2022-12-31) -0.098R, validation (2023..2026-10) -0.142R, 2x costs -0.29R; every one of 18 cells
(3 labels x 2 sides, fast-bear on/off x 2 sides, 4 UTC blocks x 2 sides) is negative in design; trigger beats random
entries (same hour, side, label) by +0.07R / +0.08R but the cost drag is about 0.15R a trade, so the net is still below 0.
Proposed `"intraday"` text:
```python
    "intraday": "ICT Sweep CISD POI v2 on perp data 2020 to Oct 2026 (round 15, 122,052 trades) lost 0.10R a trade in 2020-22 "
                "and 0.14R in 2023-26 after costs; no regime, hour or volatility gate turned it positive.",
```
Evidence: out of sample for every number (no parameter was tuned); in-sample flag: none.

### A2. `strategies/crypto-crash-rebound-v2.yaml`, the `status: retired   # ...` comment: append
`; round 15 W4 (2026-12-13): on spot daily bars, PIT top 100, 2018-2026-10: design -> +0.121R (372 tr), validation 2022-26 +0.405R (587 tr, 2x +0.379), 2025 +0.019R, 2026 +0.091R; 10 market-wide crash days carry 252R of the 237R validation total (-0.07R without the best 3 coins and 10 days); bear+mixed only (bull off) design +0.360R / validation +0.466R but fails the paper-route rule (it does not beat the shift control in design; validation without its best 3 coins and 10 days is -0.45R); stays retired`
Evidence: the +0.405R etc. are the unchanged rule's own numbers (not tuned).

### A3. `strategies/crypto-trend-donchian*.yaml`, `crypto-squeeze-breakout.yaml`, same comment: append
`; round 15 W4: regime, fast-bear and volatility gates remove under 3% of its trades (their BTC SMA200 and coin EMA100 filters already do it); validation 2022-26: v1 +0.006R, v3 +0.116R, Squeeze +0.119R (day-clustered 5th pct -0.13R); bull state -0.02/-0.08/-0.03R, mixed +0.32/+0.57/+0.47R (in-sample read, not wired)`
(Edit the numbers per file: v1 `+0.006R`, v3 `+0.116R`, Squeeze `+0.119R`; v7 not run, it is v3 plus a 1h confirmation.)

## B. Verified DSL line for a regime-filtered child of Crash Rebound v2 (NOT wired: fails the paper-route rule)
Add to `long.rules` of a copy of `crypto-crash-rebound-v2.yaml` (shared label "bear or mixed" = not bull):
```yaml
    - "btc('close <= sma(close, 200) or sma(close, 50) <= sma(close, 200)')"
```
Checked by `dsl_check.py`: on 40 coins the child's signals equal the parent's signals AND (shared label in bear, mixed) on every
bar (220 parent signals, 0 mismatching bars). Child result C1 (parent: Crash Rebound v2, grade F on all perps D-150,
retired; new: a state gate chosen on design data only, bull -0.134R n=171, bear +0.306R n=90, mixed +0.385R n=108):
design 215 tr +0.360R (2x +0.338, PF 2.96, b5 +0.039), validation 351 tr +0.466R (2x +0.436, PF 3.08, b5 +0.185,
2022 +0.454R, 2023 +0.169R, 2024 +0.866R, 2025 +0.117R, 2026 +0.149R). Fails: "design beats the shift control"
(shift +0.22R mean, max +0.43R) and "validation positive without best 3 coins and best 10 days" (-0.45R). Not a paper candidate.
In-sample flag: the gate was chosen on design only; validation was read once. Monte Carlo (5,000 day draws, C1):
mean R 5/50/95th pct +0.23 / +0.42 / +0.57, total R +97 / +238 / +404, max DD 9 / 17 / 33 R (2.3 / 4.2 / 8.2% at 0.25%
risk), chance of -5R before +5R 33%.

## C. Do not wire (measured)
| idea | result | why not |
|---|---|---|
| Swing limit shorts off (the design-chosen per-side gate; design has no positive short state) | design +30.8 pp, validation -43.4 pp (1x), max DD 9.1 -> 16.4% | chosen on a 2020-21 bull sample; round 14.5's fast-bear version P3f also lost 26 pp in validation |
| Plan volatility gate (ATR% >= 3x round-trip cost) on swing plans, LDS, DNS | removes 0.0% of plans / 0 of 433 LDS / 0 of 149 DNS | plans' ATR% median 9.2%, LDS stops >= 5%, DNS stops >= 1%: costs are 3% of risk or less |
| LDS 0.5% unless shared bull | validation -7.05 pp (1x), -1.11 pp (2x), 2x DD 12.9 -> 15.0 | cells bear 3, mixed 8 trades in design: not choosable on design |
| LDS 0.5% in fast-bear | validation +0.92 pp (1x), +1.42 pp (2x) | design cell 5 trades; round 14.5's P4f (size by L3) lost 66.7 pp; in-sample |
| DNS off in shared mixed | validation +1.17 pp (1x), +2.15 pp (2x) | 11 trades, no design data (notices start 2022); in-sample |
| ICT v2 (and v3, v4, v5) gate by regime, fast-bear or UTC block | no design-positive cell exists; v5 short-in-mixed (+0.008R design) -> validation -0.256R | nothing to gate on |
| ICT v2 volatility gate, any multiple | 3x: -0.142 -> -0.120R; 20x: 751 tr -0.025R, 2x -0.065R, b5 -0.079 | still below 0 and below the controls' margin |
| Trend rules (Donchian v1, v3, Squeeze) any gate | gates remove 0.0-2.8% of trades; "best design state" = bull -> validation -0.019 / -0.078 / -0.029R | the rule self-gates; design (2020-21 bull) cannot pick a state |
| Entry and exit changes already spent | see report.md "Spent levers" with the ledger numbers | A25, A40, A64, A68, D-182 |
