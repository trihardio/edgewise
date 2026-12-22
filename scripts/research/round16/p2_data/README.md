# Round 16 phase 2 data panel: every coin on Binance and Bybit (built 2026-12-22)

Free public data only (data.binance.vision archive, Binance fapi exchangeInfo once, Bybit v5 public market endpoints).
No keys, at most 8 connections, no strategy was run. Existing caches under `data/cache/` were read, never changed.

## Use it
- Start with `universe.csv` (one row per exchange and symbol) and `pit_rank.parquet`. `panel.py` loads a series the way the
  tests should: `panel.load("SOLUSDT", "15m")` reads the exchange the universe names and cuts at the first and last traded bar;
  `panel.members("2024-03", "41-100")` gives a tier as of 2024-03-01 from bars before that date.
- **Cut every series at its last traded bar.** The archive keeps writing flat, zero-volume bars after a delisting (1.44 M of the
  16.15 M Binance 1h bars, 9%): `last_bar` of a dead coin sits at the panel end, `last_traded_bar` is the real end. The project's
  `load()` does the same cut. `dead` uses the last traded bar.
- A coin enters on its `first_traded_bar` (plus whatever warm-up the rule needs). Bars carry no survivorship filter: dead coins are in.
- Bars are closed bars, UTC, open-time index, `datetime64[us, UTC]`, float64 columns `open high low close volume quote_volume taker`
  (`taker` = share of quote volume bought at market; NaN on Bybit and on zero-volume bars).

## What is in the panel
Panel end: **2026-11-30 23:00 UTC (1h), 23:45 (15m)**, the last full month in the Binance archive. Bars 1-22 Dec 2026 exist in
the daily archive and the Bybit API but were left out so both exchanges end together. Panel start: 2020-01-01 (the archive's first
month). Bybit-only coins start 2021-10-11.

| | Binance | Bybit |
|---|---|---|
| Symbol folders in the archive / instruments listed | 1,094 kline folders: 935 USDT perps, 42 USDC perps, 53 dated futures, 64 other (BUSD pairs, `...SETTLED` tails) | 1,184 USDT linear perps (842 Trading, 333 Closed, 6 PreLaunch, 3 PendingOpen) |
| Not a coin (no bars fetched) | 253 (205 US equity, 17 HK, 8 KR, 2 CN equity, 8 commodity, 4 pre-market, 3 index, 1 FX, 5 stable / gold / ratio by `not_a_coin`) | 355 (262 stock, 70 ETF, 8 commodity, 4 forex, 1 other) |
| **Coins** | **682: 517 live, 165 dead** (last traded bar > 30 days before the end; exchangeInfo says 515 TRADING) | 829 |
| of the Bybit coins: also on Binance | 645 of the Binance coins | 650 (634 by ticker, 16 by renamed ticker, see below) |
| **Bybit-only coins** | | **179 rows: 174 with bars (31 live, 143 dead), 5 without** (3 PendingOpen, 1 PreLaunch, STRNUSDT: API serves no bars) |
| Rows written | 1h 16,150,335 · 15m 64,600,514 · funding 2,812,877 (679 series) | 1h 1,729,137 · 15m 6,916,271 · funding 281,074 (Bybit-only rows) |
| Size on disk | 3.4 GB (1h 0.80, 15m 2.78, funding 0.04) | 0.36 GB (includes the 16 renamed coins' Bybit bars, not used) |

A coin on both exchanges is tested on its **Binance** bars (its Bybit row has `use_series = False`). 114 of the 635 Binance coins
with a Bybit row were listed on Bybit 30+ days before their first Binance bar (30 of them a year or more): those early Bybit
bars are not in the panel (`bybit_launch_days_before_binance_first_bar` says by how much). Bybit-only bars have no taker split.

Binance 1h and 15m are complete: every archive month up to 2026-11 is present for all 679 ordinary coins (checked month by
month). Funding for Binance: archive months plus the project's cached tails; 679 of 682 coins (ANT, NU, MDT: none).

## Faults found
1. **Old coin list dropped 24 real coins** (`perp_coin_symbols.json`, 657 symbols): one-letter and digit tickers (A, B, C, D, F, G,
   H, M, O, Q, S, T, W, 4), JUP and SYRUP (the `LEVERAGED` suffix regex hits UP), FRAX and USTC (`MORE_NOT_COINS`, true for the old spot
   stables, not for the 2026 perps), PREDICT (listed 2026-10; why the old list lacks it was not found) and five Chinese-named memecoins (ASCII-only regex). All are now in
   with 1h, 15m and funding. `odd_id` marks the five non-ASCII names; the live scanner cannot run those.
2. **Symbol reuse.** ANTUSDT, NUUSDT, MDTUSDT are crypto coins (Aragon, NuCypher, Measurable Data) until 2024-04-01, 2022-02-15 and
   2024-05-16, then TradFi equity perps of the same name appear in the same archive folder (MDT with no month gap: flat filler, then
   Medtronic at ~95). Only the crypto era is in `binance/1h|15m`; the equity era is in `binance/_tradfi_era/`. `reused_symbols.csv`.
3. **Archive holes** (the archive's own files, checked against a fresh download of OMGUSDT): 51 perps lack 2022-02-26..28 and
   2022-04-01..02 (120 hours each); ICPUSDT 26 days (2022-09-27), TLMUSDT 29.5 days (2023-03-30), BNXUSDT 21.6 days (2023-02-22).
   Missing bars: 1h 7,883 and 15m 31,552 in total, under 0.05%. Delist-and-relist coins hold long flat internal runs (CVC 21,567
   zero-volume hours, CTK 9,448, CVX 10,430, SLP 10,406, LIT 7,817, TLM 6,352, MAVIA 2,391, ICP 1,983): see `zero_vol_inside_1h`.
4. **Dead tails:** 1,439,034 flat zero-volume 1h bars (5,756,347 at 15m) after delistings, in 151 series (more than 24 hours). Trim as above.
5. **Spike-and-back bars** (a move above 50% undone next bar): 42, in 37 symbols (`spikes.csv`): MYXUSDT on 2025-10-10, CUDISUSDT
   2025-11-04, BULLA, LUNA, RDNT and others. All carry volume; they look like real pumps and liquidation wicks, not feed errors, but
   no second source was checked. One-bar moves above 50% that do not come back: 253 at 1h (`jump50` in `sanity.csv`), mostly listing days.
6. Clean: 0 zero opens, 0 OHLC violations (high below low or outside open/close), 0 NaN price rows, 0 duplicated timestamps, in
   the panel and in the 1,219 existing cache files (`source_checks.csv`). Bybit has no gaps (it fills quiet bars flat: 908 flat 1h bars).
7. **API refusals as HTTP 200:** every Binance zip was opened and parsed (not-a-zip and empty-frame counts: 0). Every Bybit response had
   `retCode 0` and a list. Checksums: 15,211 logged zips (12,660 15m, 1,062 1h, 1,489 funding) plus the BTCUSDT and reused-symbol
   downloads and the 40 spot-check zips, all sha256 equal to their `.CHECKSUM`; none missing a sidecar. Spot check: 40 random
   symbol-months already in the old caches (20 at 1h, 20 at 15m) re-downloaded: 0 bars differ, max price difference 0.0.
8. Bybit transient `retCode 10016 (svc error: Get kline failed)` hit 55 series in run 1; the retry added to the script cleared all but
   STRNUSDT (1h, 15m, funding: no bars served) and ANTOLDUSDT funding.
9. Helper bug: `crypto_universe._base` strips `1000000` before `10000000`, so `10000000AIDOGE` becomes `0AIDOGE`. `s1b_gaps.norm_base` uses
   its own regex (`^1(0{3,8}|M)`); the project file was not edited.

## Exclusions I would apply (flagged in `universe.csv`: `exclude_suggested`, `exclude_reason`)
- Not a coin (253 Binance, 355 Bybit): no bars fetched. The five Binance names that `not_a_coin` itself drops: PAXG, XAUT, USDC, NEIROETH, PUMPBTC.
- Under 30 days of traded 1h bars (720): Binance BTCSTUSDT (187 traded bars, then 46,486 flat); Bybit OROCHI, IGU, ZBC; five Bybit rows with no bars
  (STRN, DATAOLD01, LITENTRY, MONPRO, BP). 38 series in all have under 90 days (29 Bybit, 9 Binance): the rule decides.
- No stablecoin-like series survived the filters. Lowest median one-hour move: Bybit FTNUSDT 0.09% (price range 2.3x), KIIUSDT 0.12% (range 1.2x over 1,525 bars, thin and borderline), then Binance SUN 0.22% and BTC 0.23%.
- Keep, but know: the 16 renamed coins use Binance bars; the 11 series with 7+ days of internal flat bars and the 3 with 21+ day gaps (BNX, ICP, TLM).

## Bybit
- instruments-info: `status=Closed` **does** list delisted perps and `kline` and `funding/history` serve them: 333 closed USDT perps, deliveries back to
  2022-02-14 (9 in 2022, 8 in 2023, 39 in 2024, 155 in 2025, 122 in 2026). The task text said it does not;
  in these tests it does.
- **Missing dead Bybit perps: 0 known.** The cached delisting notices (round 12, 2022-08-11 to 2026-12-09, 515 announcements) name 313 USDT perps:
  304 are Closed in instruments-info, 9 are Trading again or not yet delisted, 0 are absent (`bybit/dead_missing.csv`). Delistings before
  2022-08 or never announced would not show; the 9 closed in 2022 are served. Unknown beyond that.
- Renamed tickers (same coin, other ticker; daily-return correlation 0.95-0.9999 with the Binance series and the price ratio exactly 1 or
  1000; `bybit/renamed.csv`): 16, e.g. 1000NEIROCTO = NEIRO, PUMPFUN = PUMP, BEAM = BEAMX, RAYDIUM = RAYSOL, RON = RONIN, SOLAYER = LAYER,
  SKYAI1 = SKYAI, HAJIMI = 哈基米, LONGXIA = 龙虾, NIULAI = 牛来, ANTOLD = ANT. Ten Bybit-only series had under 60 overlap days, so a rename
  there cannot be ruled out.
- Funding interval differs by contract (480 min on 696 perps, 240 on 552, 60 on 19, 120 on 2): `bybit/instruments.csv` `fundingInterval`.
  Bybit rates are per settlement as published; Binance rates are the archive's `last_funding_rate`.

## Point-in-time ranks (`pit_rank.parquet`)
For each month from 2020-02 to 2026-12: the coin's median daily quote volume over the 30 calendar days before the first of the month (bars
strictly earlier), at least 15 days of volume, ranked across the whole panel (Binance series, Bybit series for Bybit-only coins; a coin on both is
ranked once on Binance). Columns: `month, exchange, symbol, median_qv_30d, n_days, rank, tier` with tiers 1-40, 41-100, 101-250, 251+. 22,461 rows.
Early months are thin (9 coins in 2020-02, 77 in 2021-01, 157 in 2023-01, 546 in 2026-12), so the lower tiers fill from 2022.

## Cost of a 5-minute and a 1-minute all-coin panel (not downloaded; measured, see `estimate.json`)
Basis: exact zip sizes from the archive listing, rows = 3x or 15x the 15m panel (5m and 1m months match 15m months for every coin), throughput and
parse speed from 80 real zips of each size, parquet bytes per row from those samples. Production rate of this build was 6.8 files/s, below the
sample's 8.8-12.2, so hours are given as a range.

| Binance, 682 coins | 5m | 1m |
|---|---|---|
| Archive files (each +1 checksum request) | 22,517 | 22,517 |
| Zipped download | 6.7 GB | 30.1 GB |
| Rows | 193.8 M | 969.0 M |
| Parquet on disk (41.5 and 34.0 bytes/row) | 8.0 GB | 32.9 GB |
| Download hours, 8 connections | 0.5 to 0.9 | 0.7 to 0.9 |
| Parse CPU, one core (240k and 206k rows/s) | 0.22 h | 1.3 h (0.33 h on 4 workers) |
| Largest coin in memory | 0.73 M rows | 3.64 M rows |

Bybit-only (174 coins): 5m 20.7 M rows, about 20.8 k API calls, 0.4 h, 0.9 GB; 1m 103.7 M rows, about 103.7 k calls, 2.2 h at the 13.3 calls/s seen,
3.5 GB. Both intervals for everything: about 45 GB of parquet, 37 GB of zips, roughly 3.5 to 4.5 hours of wall time; 583 GB free. A test must read one
coin at a time (969 M rows at float64 would not fit in memory).

## Files
`universe.csv` · `pit_rank.parquet` · `sanity.csv` (per exchange, interval, symbol, year) · `sanity_symbols.csv` (per series) · `spikes.csv` ·
`binance_gaps.csv` (what the old caches lacked, why, and whether the fill closed it) · `inventory.csv` / `inventory.json` (archive listing, sizes) ·
`reused_symbols.csv` · `spotcheck.csv` · `source_checks.csv` · `estimate.json` · `bybit/instruments.csv`, `perps_classified.csv`, `rename_candidates.csv`,
`renamed.csv`, `dead_missing.csv` · `binance/{1h,15m,funding}/`, `binance/_tradfi_era/`, `bybit/{1h,15m,funding}/` · `logs/`.
Scripts, in order: `s1_inventory` `s1b_gaps` `s2_fetch_binance` `s2b_reused` `s2b2_cut_reused` `s2c_spotcheck` `s3a_bybit_instruments` `s3b_bybit_fetch`
`s3c_rename` `s3d_dead_bybit` `s4_sanity` `s4b_source_checks` `s1c_gaps_final` `s5_universe` `s6_estimate`; shared code in `common.py`, loader `panel.py`.

## Not done, not checked
- No 5m or 1m bars; no Binance bars before 2020-01 (archive start); no December 2026 bars.
- Bybit bars before a coin's Binance listing; Bybit-only bars were not compared to a second source except through the 16 renamed pairs.
- Funding for ANT, NU, MDT; Bybit funding for STRN and ANTOLD.
- `universe.csv` qv_YYYY columns are medians of daily 1h quote volume on days with volume; Bybit `turnover` is used as quote volume.
- Real Binance fees and tiers were not touched; this folder holds data only.
