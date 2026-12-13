# Round 14.5 B crypto: changes for the lead to wire

Evidence: `report.md` (tables in `out/tables.md`). Demo 100,000 USDT, no compounding, no portfolio limits (paper, D-108),
1x and 2x costs, real funding. Design = decisions 2020-01-01..2021-12-31; validation = 2022-01-01..2026-12-11.

## Change 1 (wire it): no swing limit LONGS while BTC's 30-day return is below -15%

**The label (L3 `ret30`, chosen on design data only by the pre-registered criterion):**
fast-bear on UTC day t  <=>  BTCUSDT spot daily close(t) / close(t - 30 days) - 1 < -0.15, closes to t only.

- DSL (daily bars, any crypto strategy): `btc("close < prev(close, 30) * 0.85")`
- Python, in `src/edgewise/data/regime.py` (same loader and day index as `table()`):

```python
FAST_DAYS, FAST_CUT = 30, -0.15  # round 14.5 B (L3): BTC 30-day return below -15%, chosen on 2020-21 data


def fast_bear(market: str = "crypto") -> pd.Series:
    """1.0 on sessions whose index close is more than 15% below its close 30 sessions earlier, from closes up to that
    session; NaN for the first 30 sessions. Timing as table(): a decision after a session's close reads that session."""
    from edgewise.data.market import load_ohlcv

    bars = load_ohlcv(INDEX[market], "1d", START[market])
    c = bars["close"].astype(float)
    prev = c.shift(FAST_DAYS)
    out = (c / prev - 1 < FAST_CUT).astype(float).where(prev.notna())
    out.index = _days(bars.index, market)
    return out[~out.index.duplicated(keep="last")]
```

**The bot gate (`src/edgewise/forwardtest/bot.py`, `limit_offers`):** for a job of kind `swing`, read `fast_bear("crypto")`
on the last closed UTC day; when it is 1, skip `side == "long"` in the `for side in ("long", "short")` loop. Nothing
else changes: the 15 swing offers then fill from short plans ("one a coin, on its better side" picks the short), sizes
stay `risk_pct.low` (0.3%), Listing Decay Short (1%) and Delisting Notice Short (0.25%) are untouched, intraday stays off.
Long orders already pending when the gate turns on are left alone (the measurement gates new offers only). NaN = no gate.
State today: L3 has been bear since 2026-11-13 (the shared label since 2026-12-04), so the gate is ON now.

**Measured book effect (policy P1f vs P0, unchanged book):**

| window | P0 total 1x / 2x | gated total 1x / 2x | delta 1x / 2x | max DD 1x / 2x, P0 -> gated |
|---|---|---|---|---|
| design 2020-21 | +34.59% / +23.93% | +38.76% / +28.19% | **+4.17 / +4.26 pp** | 6.51 -> 8.12 / 8.26 -> 9.02 |
| validation 2022-26 | +107.18% / +57.47% | +114.11% / +63.31% | **+6.93 / +5.84 pp** | 9.14 -> 9.14 / 12.12 -> 12.89 |
| shared-bear live week 2026-12-04..11 | -1.03 / -1.18 | -1.35 / -1.52 | -0.32 / -0.34 | |
| current L3 episode 2026-11-13..12-11 | +0.36 / +0.04 | +3.58 / +3.22 | +3.22 / +3.18 | |

- Where it acts (validation, pp 1x): shared bull +1.13, shared mixed +3.57, shared bear +2.24; all of it on the 237
  L3-bear days (13% of days). Design: bull +5.00, mixed +4.26, bear -5.08.
- Why: swing limit longs on L3-bear days lose in both windows (design 382 fills -0.027R; validation 1,203 fills -0.148R,
  PF 0.72); swing limit shorts on the same days earn in both (design 490 fills +0.158R; validation 2,116 fills +0.113R,
  2x +0.083R, PF 1.25). Under the shared label the same switch costs -28.05 pp in design and -9.67 pp in validation.
- Robustness: cut -10% gives design +2.79 / validation +15.94 pp; cut -20% gives +4.27 / +1.07 pp (positive at all three
  cuts; -15% was fixed before any result; the stronger -10% is not proposed, choosing it would use validation data).
- Without refill (slots simply not traded): design -0.03 pp, validation +2.61 pp at 1x. Most of the gain is the short
  plans taking the slots.
- In-sample flag: none. The label and the -15% cut were chosen on design data only; validation was read once.
- Caveats: the 2x drawdown is 0.77 pp deeper in validation and the design drawdown 1.61 pp deeper (fails the prereg's
  strict "drawdown not deeper" item at 2x; return/DD improves, 4.74 -> 4.91 at 2x). It lost in 2 of 8 validation L3
  episodes (2022-01..02 -0.88 pp, 2022-04..07 -0.31 pp) and in the shared-bear live week (-0.32 pp, a 17% BTC bounce on
  2026-12-09). At 1% a plan (not the bot's 0.3%) every swing number is x3.33. The swing plans stay about break-even
  after the gate (validation -1.41%, -0.002R a fill): the gate removes a loser, it does not make the plans an edge.
- Test to add: `fast_bear` is unchanged on earlier sessions when later closes change (no lookahead), and is 1 exactly
  where close/close.shift(30) - 1 < -0.15; `limit_offers` with the gate on returns no swing long row.

## Not to wire (measured)
- **W2's switch calls (P2: swing long only in mixed, swing short half size only in bull, LDS half in mixed/bear, DNS off
  in mixed):** validation +33.19 / +55.18 pp, but those calls were set on validation data (in-sample), and in design the
  same calls cost -24.69 / -18.22 pp with the design drawdown 6.51 -> 20.2%. With L3 as the bear state (P2f): validation
  +38.82, design -25.20. Not robust; do not wire.
- **Side by state (P3: shorts only in bear, longs only otherwise):** shared label -73.05 pp validation; L3 +38.15 pp design
  but -26.03 pp validation (shorts outside L3-bear earn +0.057R in validation, lose -0.151R in design). Do not wire.
- **LDS sizing by L3 (P4f: 1% in L3-bear, 0.5% otherwise):** -66.71 pp validation. Keep LDS at 1% flat.
- **LDS / DNS off in L3-bear:** descriptive only, no change. LDS in L3-bear: design 5 trades +0.332R, validation 26 trades
  -0.070R; DNS in L3-bear: validation 25 trades +0.084R (2x -0.164R), no design data (notices start 2022). Too few, and any
  rule from these cells would be chosen on validation. Watch on paper.

## Paper-route candidates
None. No new rule passes round 14's paper-route rule. Near-misses (fail only "positive without its best 3 coins and best
10 days"): N3 W2 F1.1 rally-fade short on L3-bear days (design 390 trades +0.167R b5 +0.017 PF 1.67, passes; validation
852 trades +0.113R, 2x +0.093R, PF 1.35, without best -0.107R); N8 the same only on L3-bear days that the shared label
still calls not-bear (design pass +0.195R; validation 135 trades on 27 days +0.556R, without best -0.282R; 66 of the 135
are the current episode). 25 versions were tried (see report.md); a best-of-25 near-miss is weaker than it looks.
