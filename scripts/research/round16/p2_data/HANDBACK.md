# Phase 2 data panel: hand-back (saved by the lead, 2026-12-22)

Built and checked. No strategy was run, nothing outside this folder was written, the existing caches were only read.
Disk: 578 GB free after.

## Binance
- The archive has 1,094 kline folders. 935 are USDT perps: 682 coins (517 live, 165 dead) and 253 non-coins (TradFi,
  stable, gold). The rest are USDC, dated and BUSD or "SETTLED" contracts.
- Span 2020-01-01 to 2026-11-30 (the last full archive month). Dec 1-22 left out so both exchanges end together.
- Written: 1h 16.15M rows, 15m 64.6M rows, funding 2.81M rows: 3.4 GB.
- The old coin list (657 symbols) had dropped 24 real coins, now in: A, B, C, D, F, G, H, M, O, Q, S, T, W, 4, JUP,
  SYRUP, FRAX, USTC, PREDICT and five Chinese-named memecoins.
- ANT, NU and MDT reuse symbols that later became TradFi equity perps. Only their crypto era is kept; the equity era
  is in `binance/_tradfi_era/`.

## Bybit
- 1,184 USDT linear perps, 829 of them coins. 650 are also on Binance, including 16 under renamed tickers found by
  price correlation. Tests use the Binance bars for those.
- Bybit-only: 179 rows, of which 174 have bars (31 live, 143 dead) and 5 have none. 1h 1.73M rows, 15m 6.92M rows,
  plus funding; no taker column.

## Dead Bybit perps missing: 0 known
- `instruments-info?status=Closed` does serve delisted perps, and klines and funding for them. This corrects the task
  text and PHASE2.md, which said Bybit does not.
- The cached notices name 313 USDT perps, and none is absent from that list.
- Delistings before 2022-08, or never announced, cannot be checked.

## Faults
- The archive keeps writing flat, zero-volume bars after a delisting: 1.44M 1h bars, 9% of the Binance total. Tests
  must cut at `last_traded_bar`; `panel.load` does this.
- Archive holes: 51 perps lack 2022-02-26 to 28 and 2022-04-01 to 02. ICP, TLM and BNX have gaps of 21 to 30 days.
- 42 spike-and-back bars in 37 symbols look like real pumps and wicks, with no second source. Not removed
  (`spikes.csv`).
- Clean: 0 zero opens, OHLC violations, NaN prices or duplicates.
- Checksums: 15,211 logged zips all matched their `.CHECKSUM` (BTCUSDT and the three reused symbols were fetched
  through the same check but not logged). No API refusals sent as HTTP 200 found.
- A spot check of 40 symbol-months already in the old caches showed 0 differences.

## Exclusions to apply
- The 253 Binance and 355 Bybit non-coins; no bars were fetched for them.
- Series with under 30 days of traded bars: Binance BTCST, Bybit OROCHI, IGU, ZBC, and five Bybit rows with no bars.

## 5m and 1m cost (measured, nothing downloaded; Binance, 682 coins)

| Interval | Zips | Rows | Parquet | Download |
|---|---|---|---|---|
| 5m | 6.7 GB | 194M | 8.0 GB | 0.5-0.9 h |
| 1m | 30.1 GB | 969M | 32.9 GB | 0.7-0.9 h |

- 1m also needs about 1.3 core-hours of parsing, and each coin must be loaded one at a time.
- Bybit-only (174 coins): 5m about 21k calls (0.4 h, 0.9 GB); 1m about 104k calls (2.2 h, 3.5 GB).
- Everything at both intervals: about 45 GB, 3.5-4.5 h.

Not done: the final `s4_sanity` was not rerun after the last `s5_universe` edit; `sanity.csv` and the README figures
come from the earlier run on the same bars.

Files: `universe.csv`, `pit_rank.parquet`, `sanity.csv`, `README.md`, `panel.py` (loader).
