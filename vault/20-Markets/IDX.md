---
type: market
market: idx
tags: [market, idx]
updated: 2026-11-25
---
# IDX: Indonesia Stock Exchange

Config: `config/markets.yaml → idx`. Anything marked **VERIFY** must be confirmed against IDX / your broker
before Phase 2, because these rules change.

## Mechanics
- Currency **IDR** · timezone **WIB (Asia/Jakarta, UTC+7)**, one hour behind Kuala Lumpur
- **Lot = 100 shares** · settlement **T+2**
- Trading sessions, lunch break, pre-opening/pre-closing auctions, Friday schedule: **VERIFY**
- Tick size (fraksi harga), by price: < Rp200 → Rp1 · Rp200–<500 → Rp2 · Rp500–<2,000 → Rp5 · Rp2,000–<5,000 → Rp10 ·
  ≥ Rp5,000 → Rp25 (BEI Kep-00023/BEI/04-2016; checked 2026-11-24, no change found since)
- Auto-rejection (ARA/ARB) on the reference price (previous close), regular market, **as of 2026-11-24**:
  Rp1–10: ARA Rp1 / ARB Rp1 · Rp11–14: ARA 35% / ARB Rp1 · Rp15–200: ARA 35% / ARB 7% · >Rp200–5,000: ARA 25% / ARB 7% ·
  >Rp5,000: ARA 20% / ARB 7%. Limits snap to the tick grid (ARA down, ARB up), e.g. BBCA at 5,675 → ARA 6,800, ARB 5,300.
  Source: SK Direksi BEI Kep-00157/BEI/10-2026 (ARB 7% from 2026-10-19, replacing 15%) and the 2026-10-20 change
  for Rp11–14; minimum price Rp1 since 2026-09-28. **Valid until 2026-12-31**: from 2027-01-01 BEI makes ARB
  symmetric with ARA, so update `config/markets.yaml → idx.auto_rejection` then. History: ARB cut in April 2025.
  Coded in `src/edgewise/data/snapshot.py` (Home quote panel), tested in `tests/test_snapshot.py`.
- Special monitoring board / full call auction stocks trade differently: **VERIFY** current list and rules
- Short selling is effectively unavailable to most retail accounts, so treat the market as **long-only**
- Fees: broker-specific. Set them in config (placeholders: 0.15% buy / 0.25% sell)

### Verified 2026-11-24 (research for the [[IDX Daily Brief]]; sources named, dates are when the source was last updated)
- **Trading hours, WIB** (IDX official page https://www.idx.id/en/products-services/trading-hours-and-mechanism/, mirrored by BCA Sekuritas):
  pre-opening orders 08:45–08:57:59, matching 08:58–08:59:59 · session 1 09:00–12:00 (Friday to 11:30) · session 2 13:30–15:49:59
  (Friday from 14:00) · pre-closing orders 15:50–15:59:59, random closing from 15:58, matching 16:00–16:01:59 (this sets the closing price) ·
  post-closing 16:02–16:15 at the closing price. A non-cancellation window before each auction has applied since 15 Dec 2025 (Bareksa,
  2025-12-11). A plan to lengthen trading hours was deferred (Katadata and KabarBursa, Sep 2026). This settles the old **VERIFY** on sessions
  and auctions above; Friday and the auctions are as listed, nothing else was checked.
- **Fees:** Stockbit 0.15% buy / 0.25% sell, the sell side including the 0.1% final income tax (Stockbit help page, updated 16 Oct 2026). These
  match the placeholders above. Secondary sources, medium confidence: Ajaib about 0.1513% / 0.2513%, Mirae 0.15% / 0.25%, Indo Premier
  0.19% / 0.29%, Mandiri 0.18% / 0.28%. Rassam's own broker rate is not known to Edgewise.
- **Day trading:** buying and selling the same stock on the same day in the regular market is allowed. Settlement is T+2 with netting
  (IDClear; Stockbit Snips, 20 Oct 2026).
- **Lower price limit (ARB), two dated records.** One source says a uniform 15% from 8 Apr 2025 (Stockbit Snips; single source).
  `config/markets.yaml` records 7% from 19 Oct 2026 (Kep-00157/BEI/10-2026, cross-checked on BBCA's limits earlier). The history before
  Oct 2026 is single-sourced; do not build a backtest on exact ARB dates before then without a second source.
- **Measured round-trip cost, not the 0.4% below:** fees 0.15% + 0.25% plus one tick of slippage each way is about 1.3% at the median stock,
  because one tick is 0.44% of the price at the median ([[2026-11-24 IDX Brief day-by-day]]).

## Data
- yfinance uses the `.JK` suffix (`BBRI.JK`). Check corporate-action adjustments and missing days.
- Disclosures: IDX keterbukaan informasi; KSEI ≥5% ownership reports
- Foreign flow and broker summary are widely watched locally. Access to broker summary data is limited.
  - *Added 2026-11-24:* per-stock **foreign buy and sell are free** from the exchange's own daily summary (in shares; rupiah = shares x close,
    a proxy within about 10% of news totals). Broker summary still needs paid data: the free endpoint gives each broker's total value only.
    See [[IDX Daily Brief]] and [[Data Sources]].
- The heatmap's LQ45 list (`config/universe/lq45.csv`) comes from id.wikipedia.org/wiki/Indeks_LQ45; the page does not say which review period its table shows, so it can lag IDX's current list. IDX-IC sectors had no reachable source, so the heatmap groups by Yahoo Finance's sectors. IDX80 could not be sourced properly (2026-11-23).

- **Yahoo IDX 1h bars: the 09:00 Jakarta bar has zero volume** on almost every day (measured 2026-11-25, 2025-06-01 to
  2026-11-20: BBRI 345 of 350 days, BBCA 346 of 350; other hours about 0.5%). Prices are there, volume is not. So any
  volume-weighted intraday measure on Yahoo IDX 1h (`avwap('D')`, `rvol`, CMF) leaves out the opening hour: the
  [[IDX Intraday VWAP Reclaim]] and [[IDX Intraday ABCD Reversal]] backtests use a VWAP that starts at 10:00, not the
  exchange's. Found while building the Strategy panel's examples (D-059); the time-filter example uses NASDAQ:NVDA 1h instead.
  - *Added 2026-11-26:* the same quirk broke the stock batches. The clean filter's "no zero-volume session" rule tested
    each hourly bar, so nearly every hourly entry was refused and every IDX intraday batch reported "never fired". Fixed
    in `backtest/pumps.py` (it now tests a session). **An IDX hourly batch run before 2026-11-26 is not valid** (D-072).
- **Yahoo serves today's unfinished daily bar under today's date** (seen 2026-11-26 at 00:49 Jakarta: a US bar dated
  25 Nov while New York was still trading). Read as a close, it leaks the future into any "known at 16:30" or "known at
  08:45" calculation. `brief/predict.py → finished` drops a bar until its market has closed; Yahoo also drops single
  symbols from a batch download now and then (`^TNX` and `^HSI` on one run), so the download asks again per symbol.
- **No usable free daily series** for coal (Yahoo `MTF=F`: flat on 10% of days, ends 2025-12), palm oil or nickel
  (`KPO=F`, `FCPO=F`, `NI=F` return nothing), checked 2026-11-26.

## What moves IDX
Bank Indonesia rate decisions · USD/IDR · foreign flows · commodity prices (coal, nickel, CPO, gold) for
resource names · MSCI/FTSE index rebalances · dividend season · government/SOE policy.

## Strategy notes
- *Added 2026-11-26 (D-072):* **all eight IDX intraday strategies lose on LQ45 hourly bars out of sample** (Apr to Nov
  2026, costs in): −0.12R to −0.67R a trade. Tried: opening-range break, prior-day high break, prior-day low sweep,
  RSI-2 snapback, squeeze release, gap-down reversal, VWAP reclaim, ABCD reversal. The test months were a falling
  market and all are long only; a rising period cannot be tested (Yahoo keeps two years of hourly bars). Do not add
  another long-only hourly idea without a new data source or a new kind of information.
- *Added 2026-11-26:* the IHSG's direction is callable only at 08:45, after the US close (59.0% against 52.3%), and
  that works through the opening gap. Nothing known at 16:30 calls it. Fibonacci, swing and pivot levels held no more
  often than a random price; only the 200-session average did ([[2026-11-26 IHSG direction model]]).
- Round-trip costs (~0.4% with placeholder fees) kill most intraday scalps. Prefer swing/position timeframes.
  - *Added 2026-11-24:* with one tick of slippage each way the measured round trip is about 1.3%, and swing picks lost too
    ([[IDX Brief Picks]]).
- ARA/ARB limits create gaps that backtests must model (no fills beyond the limit).
- Liquidity varies hugely, so screen by average traded value first.
- The IDX Brief's cached daily bars (`data/cache/brief/idx_daily.parquet`, Yahoo, `auto_adjust=False`) are **not
  split-adjusted**: a split looks like a crash and a reverse split like a pump. `python -m edgewise pumps` counts daily
  moves past the 35% price limit as `limit_breaks` so those are checked before a stock is called a pump. On that data 6
  of the top 30 pump candidates had one (FORU -98.5% from its high) (2026-11-25).
- Real multi-baggers dominate IDX small-cap backtests: on All IDX, 69 trades that more than doubled (MORA +1,814%, LUCY,
  BLUE, PGUN in 2025) carried more R than a whole strategy's pool. Read the median stock, cap winners with a target, or
  use the junk filter (D-046, D-048) (2026-11-25).


## Added 2026-11-25: per-stock analysis references
- [[IDX Stock Analysis Metrics]]: how to read every figure on an IPOT-style stock page (order book, ARA/ARB, HAKA/HAKI,
  broker summary and its missing evidence, foreign flow, free float, SID, concentration, consensus quality, valuation and
  cash checks, corporate actions), a checklist of what else moves a stock, and fixes for the app's data quirks.
- [[IDX Stock Analysis Sources]]: which of those figures a free source fills, with the exact `www.idx.id` endpoints, and
  a cross-check of BUMI's 24 Nov 2026 figures. Broker code list: `config/idx_brokers.yaml` (SS = Supra Sekuritas, not Samuel).
- IDX free float is published quarterly with the shareholder (SID) count (BUMI 43.11% on 30 Sep 2026, Rule I-A as amended by
  Kep-00045/BEI/03-2026, minimum 15% for most companies); the monthly >1% holder file flags controller affiliates.
