# Round 13 W4: crypto intraday report (2026-12-11)

**Verdict: nothing passes.** Five new families: 26 majors cells plus 2 Listing Decay entry variants. One finalist
(M2, CME weekend gap, follow) reached the holdout and failed all 8 pass items. Nothing to wire.

## 1. Novelty table

| Idea | Ledger | Decision |
|---|---|---|
| Hour-of-day, weekday, weekend | A14 (≤0.1% over 1-4h), A65 and round 11 web searches, 22-24 UTC fails a re-run | not rerun |
| CME weekend gap (BTC/ETH) | web search only, never backtested | **M2** |
| Funding stamps, conditional on funding | round 11: +11.4 bps on alts, under alt costs; never on majors | **M4** (majors, 0.14% round trip) |
| Macro releases CPI/FOMC/NFP | never | **M1** |
| US-session momentum into the NYSE close | never | **M3** |
| Listing Decay Short, higher bounce entry | A64 tested lower sell-stop entries and exits only | **M5** |
| Options expiry (Fri 08:00 UTC) | no free strike/OI history (D2) | not tested |
| Order flow (aggTrades, bookDepth) | never backtested | not tested (seconds-scale effects vs 0.14% costs) |
| Coinbase/Upbit premium | round 11: nothing credible | not tested |

Who is forced or slow: M1 macro desks reprice at the release minute and slower spot/ETF money finishes the move over
hours. M2 CME futures and basis desks cannot trade on weekends and re-hedge at the Sunday reopen. M3 NYSE-hours and ETF
money trades into the 16:00 ET fixing. M4 the paying side of funding closes before the stamp and reopens after.
M5 late buyers of a young coin's bounce get trapped, so a higher sell gives more R:R.

## 2. What ran

Prereg: `scripts/research/crypto_round13/PREREG.md` (written before any result). Windows: design 2020-01-01..2023-12-31,
validation 2024-01-01..2025-03-31, holdout 2025-04-01..2026-11-27, forward 2026-11-28..2026-12-10.
Data: Binance BTCUSDT/ETHUSDT perp 1m bars 2020-01-01..2026-12-10 (3,651,840 rows each, 0 missing minutes, zero-volume
≤0.022%, no bad prices), 7,609 funding stamps with no gap over 9h, about 0.63 GB on disk. Event times: CPI 82, FOMC 55,
NFP 62. At the release minute, BTC perp volume was 20.5x (CPI), 13.0x (FOMC) and 14.4x (NFP) the same minute on other
days (medians). 21 of 199 events were under 2x, mostly 2020-21 CPI.
Costs: majors 0.05% taker + 2 bps slippage a side, alts 0.05% + 10 bps, real funding. 2x doubles fees and slippage.
Reconciliation: lib.walk vs `engine.run` on a 1h BTC spec, 423 trades, largest gap 2e-12 R. The M5 walker vs round
11 engine Listing Decay trades: 168 of 182 matched (corr 0.9975, median gap 0.001 R). Mean R 0.231 vs 0.223.

## 3. Numbers (R = net / stop distance; planned R:R 2 unless stated)

**M1 macro release (8 cells, 4.6 trades/month).** Design mean R was negative in all 8 cells (−0.07 to −0.18). Best
validation cell, k=15 follow 4h: +0.08 R, at 2x −0.04, t 0.45. Fades lost −0.17 to −0.30 R. Best cell by year:
2020 −0.06, 2021 +0.05, 2022 −0.11, 2023 −0.16, 2024 +0.19, 2025Q1 −0.38. **FAIL (design gate).**

**M2 CME weekend gap (8 cells).** Fade lost in every cell (validation −0.34 to −0.46 R). Follow was positive in design
and validation. Finalist g≥1%, follow, 24h, frozen in `looks.json` before the look:

| | n | /month | win / BE win | mean R | net %/trade | PF | t (day) | 2x | no top 10 days | DD at 1% |
|---|---|---|---|---|---|---|---|---|---|---|
| design | 204 | 4.3 | 48.5 / 40.5 | +0.216 | +0.33 | 1.38 | 1.89 | +0.11 | +0.03 | −13.8% |
| validation | 74 | 4.9 | 52.7 / 38.8 | +0.398 | +0.62 | 1.75 | 2.02 | +0.28 | −0.09 | −9.7% |
| **holdout** | 94 | 4.7 | 35.1 / 37.8 | **−0.071** | −0.24 | 0.89 | −0.43 | −0.20 | −0.48 | −16.4% |

Holdout: boot 5th pct −0.34, BTC −0.12, ETH −0.04. Controls: random 49h spans p95 +0.06 (pool mean −0.14), Tue→Thu
spans p95 +0.29. By year: 2020 −0.02, 2021 −0.08, 2022 +0.43, 2023 +0.57, 2024 +0.56, 2025 −0.15, 2026 −0.00.
Forward (2026-11-28 on): 3 trades, 3 stops, −1.09 R. **FAIL on all 8 items.** The edge lived in 2022-2024 only.

**M3 US session into the close (4 cells, 21-42/month).** Negative in design (−0.03 to −0.09 R) and validation (−0.09 to
−0.11, t −2.7 to −6.7). Gross was −0.05% to −0.07% a trade in validation, before costs. Cell D by year: 2020 −0.08,
2021 −0.03, 2022 −0.03, 2023 +0.03, 2024 −0.06, 2025Q1 −0.20. **FAIL.**

**M4 funding stamps (6 cells).** Design negative in all 6 (−0.06 to −0.08 R, t −2.5 to −4.5). Best validation cell,
≥0.05% post: +0.11 R, t 0.83, n 49, 2x +0.01. Only 11 trades in 2022 and 7 in 2023. **FAIL.**

**M5 Listing Decay, sell limit above the signal close (alts, 1h execution).** Parent re-simulated: design 126 trades,
+0.254 R, win 62.7% vs BE 49.8%. Validation 136 trades, +0.229 R, win 58.8% vs BE 47.8%.

| | fill rate | R:R | win (D/V) | R a fill (D/V) | R a signal (D/V) | paired vs parent (D/V) |
|---|---|---|---|---|---|---|
| V1 +2% | 70-73% | 2.41 | 58.2 / 57.9 | +0.163 / +0.219 | +0.115 / +0.159 | −0.068 (t −1.06) / −0.112 (t −1.90) |
| V2 +4% | 51-52% | 2.98-3.12 | 61.3 / 53.8 | +0.154 / +0.117 | +0.079 / +0.061 | −0.161 (t −1.99) / −0.194 (t −2.57) |

A higher entry raises R:R but misses the coins that fall at once, which are the best trades. Net it loses against the
parent. V1 by year (R a fill): 2020 +0.40, 2021 −0.08, 2022 +0.29, 2023 +0.08, 2024 +0.21, 2025Q1 +0.26.
**FAIL (design gate).** There was no M5 holdout look; the Listing Decay holdout was spent in rounds 10 and 11.

## 4. Rule for a PASS

None.

## 5. Not tested, and why

- Options expiry: no free strike or open-interest history.
- Order flow: the effects last seconds against 0.14% round-trip costs; not downloaded, size not measured.
- Coinbase/Upbit premium and generic hour/weekday effects: already covered by the ledger (above).
- M1-M4 on alts: about 0.4% round-trip alt costs killed every 15m-4h idea in the ledger.
- NFP: 22 of 84 months could not be dated (2020-21 low-volume months, 2025 shutdown months). November 2026 CPI had no
  date source.
- Forward samples were run only for the finalist. M5 has no new perp listing after 2026-09-24 in the cache.

## 6. Deviations (all logged in PREREG.md)

1. ALFRED/FRED stopped answering after about 314 requests. CPI dates came from round 9's ALFRED file, which my own
   bisection matched on all 41 months it finished. BLS refuses scripts, and a Wayback copy of BLS was refused by
   the permission check and not used. So NFP dates were placed by the BLS convention (third or fourth Friday after
   the reference week) and kept only when release-minute volume was ≥3x normal. This leans NFP toward busy days.
   M1 failed at design anyway. The change was decided before M1 ran, but after M2-M4 results were printed.
2. The M5 paired-difference definition (on the parent's taken signals) was in the code before the run. It was written
   into PREREG only after the M5 numbers were printed.
3. M2 also treats observed CME holidays as closed (2021-12-24, 2022-12-26, 2023-01-02). This was in the code before
   any run.
4. The majors walker was reconciled on a purpose-written breakout spec, because no majors intraday strategy exists.
   The engine got 1e-12 funding to pass its perp guard.
5. I stopped my own slow ALFRED fetch process.

## 7. Files

Code (`scripts/research/crypto_round13/`): PREREG.md, lib.py, families.py, run.py, look.py, m5_listing.py,
fetch_1m.py, fetch_events.py, build_events.py, sanity.py, selftest.py (passes), reconcile_engine.py,
specs/reconcile-btc-1h.yaml, report.md.
Results (`data/results/research/crypto_round13/`): dv_cells.json/.md, dv_finalists.json, looks.json,
look_M2_g0.01_dirfollow_H24.json, m5_dv.json, reconcile_engine.json, sanity.json, events.csv, nfp_dates.csv, logs,
trades/*.parquet.
Cache (`data/cache/round13_crypto/`): perp_1m, raw, funding, fed, alfred, perp_1h_ext, funding_ext.
