# Round 16 W2: exact edits for the lead (none made by W2)

No new crypto rule passed. Nothing goes to the paper route from W2. The edits below are the measured ones.

## 1. Forced-Flow Book sizing: V32 (equal risk contribution), conditional
- Edit: the bot's FLAT sizes (`src/edgewise/forwardtest/bot.py` FLAT / `RISK_CAP`, and `options.py size()` for V36):
  Listing Decay Short 1.0% -> 0.26%; V36 condor max loss 0.25% -> 1.0% of equity per coin; Delisting Notice Short
  stays 0.25%. The 5% open-risk cap stays.
- Measured (2024-07-01..2026-10-31, round 15 book code, cap 5%, median of 50 same-time orders):
  current +45.4% at 1x, max DD -8.7%, Monte Carlo 5th pct +7.3%, P(loss) 2.1%; 2x +24.7%, DD -10.7%.
  V32 +58.0% at 1x, max DD -5.5%, MC 5th pct +25.3%, P(loss) 0.0%; 2x +34.6%, DD -7.4%.
  Most of the gain is the cap binding less (448 of 468 trades taken vs 308): DNS +25.3% (115 trades) vs +19.5% (97);
  V36 +10.0% vs +2.6%; LDS +11.3% (234 trades) vs +16.3% (121).
- Evidence: the sizes were chosen from each part's DESIGN trades only (1 / design stdev of R), but the scoring window
  was read before (round 15 book, Table C): in-sample for the book as a whole. The 2x book now uses V36's real 2x R
  (round 15 used its 1x R; deviation 8), which lowers the CURRENT book's 2x from +26.2% to +24.7%.
- Against it: V36's own validation is thin (+0.060R, 2x +0.008R, 167 trades, round 14), and V32 puts 4x more on it;
  LDS at 0.26% gives up the part with the longest record. Recommendation: wire V32 only when V36's paper record
  (on paper since D-190) reaches its promotion line (30+ trades >= +0.15R); until then keep current sizes.
  Reference trade list: `out/f3_V32_book_trades.csv` (part, entry, exit, r1, r2, risk).

## 2. Screener / paper: watch rows carry no trade plan (calls.md rule 1)
- Edit: in the crypto scan output, rows with `watch_only: true` get no entry / stop / target and no Paper button (or
  a one-line confirm with the measured result, e.g. ICT "retired: -0.142R a trade, 122,052 trades, R15-12").
- Measured effect on the paper ledger (in-sample, one tape, 3 days): removes 48 trades, -18.16R; crypto total would
  have been +12.8R instead of -5.33R. History agrees (R15-12, A70).

## 3. Screener: tag each crypto row "measured" (passed a test: LDS, DNS, V36) or "unmeasured" (calls.md rule 9)
- No measured effect (a label); it makes the choice explicit.

## 4. Keep as is (measured, no change)
- Intraday level-limit plans stay off both sides (D-175): paper shorts +29.7R are one falling week; history -0.057R
  a plan every year (A72).
- Fast-bear gate stays on swing limit longs only (D-190); not extended to strategy swing longs (R15-13, R15-14).
- No per-day call cap for return (calls.md rule 7).

## 5. Ledger rows (for the vault phase)
| ID | Idea | Side | Data | Windows read | Headline numbers | Verdict | Source |
|---|---|---|---|---|---|---|---|
| R16-1 | Noise-band trend-day capture (Zarattini, Aziz, Barbon 2024) adapted to 24/7: 14-day same-minute noise band from the UTC (or 13:30 UTC) anchor, 1/10/15/30m marks, VWAP/band trailing exit, stop at anchor | both | BTC/ETH/SOL perp 1m 2020-2026-12-10 | Design only | 12 versions -0.053 to -0.296R; gross -0.050% to +0.018% a trade vs 0.14% round trip; day/regime cells: mixed+fast +0.091R (413, boot5 -0.133), Monday +0.058R (1,242, boot5 -0.017, 2x -0.032) | fails (F4; no intraday momentum from a session anchor in 24/7 crypto) | round16/w2_crypto |
| R16-2 | Condor when DVOL is rich vs a HAR forecast of next-week RV (fixed design threshold), daily or Friday decision | none | round 14 engine M trades 2021-04..2026-12 | Design; one validation read for V21, V24 | Design V21 +0.076R (130), V24 +0.106R (81), both beat controls; validation V21 -0.017R on 25 trades, V24 -0.167R on 4: the IV/forecast ratio sits lower after 2022, so a fixed design threshold rarely fires | fails (threshold not stationary) | round16/w2_crypto |
| R16-3 | Forced-Flow Book sizing levers (quarter Kelly, equal risk contribution, regime off-cells) | both | the three parts' trade lists | sizes from design; scored 2024-07..2026-10 (read before) | ERC (LDS 0.26%, V36 1%, DNS 0.25%): +58.0% 1x, DD -5.5%, 2x +34.6% vs current +45.4% / -8.7% / +24.7%; Kelly +42.5%; regime cells: no part negative in any regime (no-op) | ERC better in-sample; wire only after V36's paper promotion line | round16/w2_crypto |
| R16-4 | Forecast-band breach (vol surprise) on 15m decisions: continuation, fade, limit retest | both | BTC/ETH/SOL perp 1m | Design only | band coverage 82-83% on design (the forecast holds); 4 versions -0.063 to -0.202R, gross -0.070% to +0.032% | fails (F4: a breach has no follow-through) | round16/w2_crypto |
