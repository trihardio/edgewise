# Round 15 W2: changes for the lead

**No strategy, config, bot or scan change: nothing passed.** V33 is the only finalist. It failed its one validation
read: -0.448R without the best 10 days, and positive in 1 of 2 validation years. So it does not enter the paper route
(`config/risk.yaml → paper_route`: rules that failed a held-back look stay out). All evidence below is from this
workstream. Design numbers are in-sample; V33 validation is the one held-back read.

## 1. Crypto research ledger (vault/30-Research/Crypto research ledger.md): rows to add (lead edits the vault)

Table A:
- **R15-W2-F1: BTC-impulse lead-lag, 15m and 1h, long and short, 555 PIT top-100 alt perps.**
  - Parents: A14 and A46.
  - 20 versions: k 3/4/5, gap 0.6/1.2%, E1/E2/E3, H 4/8, ranks 41-100, gates, break-even.
  - Ungated design is -0.04 to -0.18R. Gross +0.15 to +0.26% a trade on the market and stop versions against a
    0.30% round trip.
  - V33 (limit, long, fast bear) passes design: +0.310R, 2x +0.264R, PF 3.27, boot5 +0.076, beats both controls.
  - V33 fails validation: +0.161R, 2x +0.056R, without the best 10 days -0.448R; 2025 +0.641R, 2026 -0.175R; one day
    (2025-03-02) is 66R of 47R.
  - Causes: F4 (ungated); F2, F5 and F12 (V33).
- **R15-W2-F2: idiosyncratic 15m volume shock with taker flow, continuation and fade, BTC flat.**
  - Parents: A17, A18, A48-A50.
  - 8 versions.
  - Continuation is -0.11 to -0.15R and worse than both random controls; gross -0.16 to -0.51%.
  - Fade had 10 (vz 4) or 77 (vz 3) design trades, all negative.
  - Causes: F4 and F12. The volume shock carries reversal, not continuation (matches daily literature).
- **R15-W2-F3: hourly cross-sectional dispersion, beta-hedged, holds 6 or 12h.**
  - Parents: A57-A59, A63.
  - 6 versions: momentum, reversal, funding-adjusted; E1/E2.
  - -0.04 to -0.10R, negative in every regime, vol, side and year cell. Gross about 0 (momentum -0.06%, reversal
    +0.05%) against 0.47% hedged costs.
  - Cause: F4, with no information.

Table C (windows spent):
- LTF validation 2023-01-01 to 2026-10-31 was read once, for R15-W2-F1 V33 only.
- F2 and F3 validation is unread.

List E (still open, untested):
- BTC-to-alt lag at 1-5 minute resolution (the literature's horizon) with maker exits.
- The crash-bounce catch-up as an event rule once there are many more fast-bear event days (59 so far).

## 2. Data (no change made; suggestion)
- The shared 15m set (`data/cache/binance_vision/perp_15m`, 60 coins) is survivor-leaning. It covers 57% of design
  and 37% of validation member months. A full PIT 15m set (499 more coins, 5,241 coin-months, 744 MB, git-ignored) now
  sits in `scripts/research/round15/w2_alts_ltf/data/perp_15m/`. Moving it to `data/cache/binance_vision/perp_15m_pit/`
  would let later rounds use it. This is the lead's call; nothing was moved.

## 3. DSL spec, only if a later round revives F1 (not needed now)

`docs/strategy-dsl.md` / `src/edgewise/strategies/expr.py` lack three functions V33 used.

`btc_impulse(n=672)`:
- What: BTC's 1-bar log return at bar t, divided by the std of BTC's previous n 1-bar log returns (bar t excluded).
- Source: the same bar size, read from the BTC **perp** (the current `btc()` reads spot).
- Causality test: compute on a frame, truncate the frame and BTC at bar t, recompute; the value at t must be equal.
  Inject a +50% BTC bar at t+1 and assert the value at t is unchanged.

`beta_btc(hours=720, min_hours=500)`:
- What: the OLS slope of the coin's hourly log returns on BTC's, over the hours that closed at or before bar t's
  open, clipped to [0.3, 3].
- Data: needs 1h bars for both, whatever the strategy timeframe.
- Causality test: as in `causal.py`. Truncate the 1h bars at t + bar - 1h; the beta at t must be unchanged. Shift a
  future hour; the beta at t must be unchanged.

`fast_bear("crypto")`:
- What: 1 when BTC's daily close of the last closed UTC day is more than 15% below the close 30 days earlier
  (`data/regime.fast_bear`), read as `fast_bear_now` does.
- Causality test: the value on day D uses closes to D-1 only.

What the live crypto scan (`src/edgewise/screener/scan.py`) would need:
- More history per coin: 673+ 15m bars (two requests at `BARS = 499`) plus 720+ 1h bars.
- A scan at each 15m close: the forward bot's awake-time cadence would miss most 15m impulses.
- A limit-order paper path with fill-through.

Measured effect if wired as V33: none worth having. Validation is +0.161R a placed order, carried by one day, and
2026 is negative.

## 4. Engine notes (no change requested)
- `entry.limit` fills on a touch at the taker fee. The round 15 brief wants fill-through by a tick at the maker fee.
- The crypto `entry.stop` uses tick 0.
- Funding is flat and prorated, not per stamp.

None of these changed a verdict here: the simulator used the stricter rules and matched the engine exactly on market
entry, stop entry, break-even and partial trades (`out/reconcile.md`).
