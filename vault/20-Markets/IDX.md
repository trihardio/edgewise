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
  > [!question] 2026-12-05: the "symmetric from 2027-01-01" plan comes from the September decree (Kep-00136/BEI/09-2026). The October decree
  > (Kep-00157/BEI/10-2026) that replaced it covers only 19 Oct to 31 Dec 2026 and says it will be re-evaluated. No source read confirms the 2027 plan
  > survived. See the 2026-12-05 evidence review section below. Verify against IDX circulars before changing `config/markets.yaml`.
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
- **Yahoo IDX daily bars carry no-trade filler rows, mostly 2016-2019** (measured 2026-11-28): flat bars (high = low) with
  zero volume on Jakarta holidays and suspensions. BBRI 2018 has 261 rows (every weekday; a normal year has about 245),
  29 of them filler; ASII and ADRO show the same 7-11% in 2017-2018. 2009-2015 and 2020 on are clean for liquid stocks.
  The filler shrank ATR and stretched every n-bar lookback in the swing batches (which start in 2018).
  `data/market.py → _drop_idx_filler` now drops those rows on IDX daily and weekly bars. Intraday bars are left alone.
  - *Added 2026-11-28 (round 6, all 838 stocks, 2009-2026):* counted over every stock, filler is 30% of rows in 2009,
    about 5% in 2010-2013 and 2021 on, 23-28% in 2014-2018. "Clean" above holds for filler only, see the next bullet.
- **Yahoo's IDX daily `open` is a copy of the close before 2015** (measured 2026-11-28, all 838 stocks, filler dropped):
  on liquid stocks (20-day median value ≥ Rp 5 bn) open = close on 72% of bars in 2009, 89-92% in 2010-2012, 38% in
  2013, 57% in 2014 and 9-13% from 2015 (BBRI 2011 85%, TLKM 2011 100%). High and low are real (flat bars 0.1-1.7%).
  Illiquid stocks also have 38-49% flat bars in 2009-2013 against 9-15% from 2018. A daily backtest fills at the next
  open, so before 2015 it mostly fills at the next close, and any rule reading `open` (gaps, candle bodies) is wrong
  there. Copying close into open on 2018-2026 moved demo returns by -65% to +94% (relative) depending on the strategy, so read
  pre-2015 backtest years apart from later ones. See [[2026-11-28 IDX strategies round 6, long window]].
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

## 2026-12-05 evidence review: IDX mechanics that bear on stops and limit entries
Checked on 2026-12-05. `idx.co.id` refused script requests (HTTP 403), so no IDX page was read directly. The rules below come from
broker help pages, Indonesian business press and search summaries of IDX press releases; each row names its source and date. Rules
that can change are marked. Nothing here was backtested.

### Rules, with dates and sources
| Item | Rule as of 2026-12-05 | In force since, decree | Source and confidence |
|---|---|---|---|
| Lot | 1 lot = 100 shares in the regular and cash markets. An odd-lot rule was not found | long-standing | BCA Sekuritas help page (mirrors IDX; footer date 22 Sep 2025). Medium to high |
| Tick (fraksi harga) | Under Rp200: Rp1. Rp200 to under 500: Rp2. Rp500 to under 2,000: Rp5. Rp2,000 to under 5,000: Rp10. Rp5,000 and above: Rp25. The step is fixed for the trading day and changes the next day if the close is in another band | table unchanged from the 2016 one above. Sources name three decrees: Kep-00196/BEI/12-2024 (BCA), Kep-00003/BEI/04-2025 and Kep-00136/BEI/09-2026 (Indonesian-language pages seen in search) | BCA Sekuritas; decree text not read. Table: high. Decree number: low |
| Minimum price | Rp1 (was Rp50) | 28 Sep 2026, Kep-00136/BEI/09-2026 dated 21 Sep 2026 | Katadata 2026-09-21; Feastin 2026-09-27. High |
| ARA (upper limit) | Rp1 to 10: plus Rp1. Rp11 to 200: 35%. Above Rp200 to 5,000: 25%. Above Rp5,000: 20% | unchanged in the 2026 decrees | Pintar Saham table, Katadata. High |
| ARB (lower limit) | Rp1 to 10: minus Rp1. **Rp11 to Rp14: minus Rp1** (amendment, PR 96/BEI.SPR/10-2026, from 20 Oct 2026 per the English release; one source dates it differently). **Above Rp14: 7% in every band** | 19 Oct to **31 Dec 2026**, Kep-00157/BEI/10-2026, replacing Kep-00136/BEI/09-2026; "will be re-evaluated" | Kumparan 2026-10-19; Stockbit Snips 2026-10-19; Pintar Saham; IDX press release 2734 (summary only). High until 31 Dec 2026 |
| ARB after 31 Dec 2026 | **Not settled in what I could read.** The September decree set ARB equal to ARA from 1 Jan 2027 (Katadata 2026-09-21; EmitenNews 2026-09-23). The October decree that replaced it covers only 19 Oct to 31 Dec and says it will be re-evaluated. No source says whether the 1 Jan 2027 symmetric plan survived | decision due around 31 Dec 2026 | Ajaib lists the 31 Dec evaluation as a watch item. Low. **Check before 2027-01-01** |
| ARB before Oct 2026 | 15% uniform for prices above Rp10, 28 Sep to 18 Oct 2026 | Kep-00136/BEI/09-2026 | Katadata, EmitenNews. Medium. Earlier history conflicts, see below |
| Special monitoring board, full call auction (FCA) | Trading only by periodic call auction, five a day Monday to Thursday (orders until 09:55, 10:55, 11:55, 14:55, 15:55; random close two minutes before each match), four on Friday (Friday count from one search summary). Price limits 10% above Rp10 and Rp1 steps below; a plan for tiered limits (35/25/20%) was proposed, status unknown. Marked X in apps | FCA since 25 Mar 2024. Criteria 1, 6, 7 and 10 removed and about 92 stocks released on 28 Sep 2026 (Peraturan I-X; one source cites Kep-00139 and Kep-00140/BEI/09-2026 for the I-X and II-X changes) | Stockbit Snips 2026-09-17; Feastin 2026-09-27. Medium. Limits after Oct 2026: not confirmed |
| Pre-opening and pre-closing | Pre-opening orders from 08:45; unmatched orders carry into session 1 unless beyond the limits. The closing price is set by the pre-closing auction (15:50 to 16:00). Post-trading matches at the closing price by time priority | schedule as in the verified-2026-11-24 block above | BCA Sekuritas; IDX page via BCA |
| Non-cancellation periods | Pre-opening 08:56:00 to 08:59:59 no amend, 08:56:00 to 08:57:59 no withdraw. Pre-closing 15:56:00 to 16:01:59 no amend, 15:56:00 to 15:59:59 no withdraw. New orders still allowed | 15 Dec 2025 | BCA Sekuritas; Kontan, InfobankNews, Bareksa (Dec 2025). Medium to high; sources differ by a minute or two |
| Order types | Limit, FAK (fill and kill), FOK (fill or kill), MTL (market to limit). Market-style orders reach at most 10 price steps from the best bid or offer | long-standing | BCA Sekuritas (the table text is partly garbled; detail per type unverified) |
| Stop orders | **No exchange stop order found.** "Stop loss" and "Auto Order" are broker software that sends an order when the trigger price is reached. Stockbit's Auto Sell has stop-loss and take-profit with a trigger condition; MOST limits strategies to 30 days | broker-specific | Stockbit Snips (2022 pages), MOST help. Medium; check the owner's broker |
| Market-wide halt | IHSG down 8%: 30-minute halt. Down 15% after reopening: another 30 minutes. Down 20%: trading may be suspended to the end of the session or until OJK decides. Orders usually stay queued in a halt; a suspension often cancels them (one source) | 8 Apr 2025 | Media Indonesia. Medium |
| Halts in 2026 | 28 Jan (13:43 JATS, close 8,320.56, -7.35%), 29 Jan (09:26, index 7,654.66, close 8,232.20), 16 Oct (09:00 JATS, open 5,393.92 from 5,863.78, -8.01%; fell about 11% after the reopen) | | Periskop 2026-10-16 |
| Settlement | Regular market T+2, netted and guaranteed by KPEI. Cash market T+0. No IDX or KSEI plan for T+1 found; KSEI's 2026 settlement item is "omnibus settlement" | long-standing | BCA Sekuritas; Emitennews; KSEI items. Medium |

### History of the lower limit (do not pin exact dates without the circulars)
Sources disagree: a Jakarta Post headline dates a 7% lower limit to March 2020; a VOI headline (year not checked) and EmitenNews put an asymmetric 15% ARB
from 5 June 2023; one Stockbit page and the note above put a uniform 15% from 8 April 2025; September and October 2026 changed it again
as in the table. The 2018 to 2026 design data therefore spans several ARB regimes. I could not rebuild the earlier ones from sources read.

### What each rule means for a stop order
- **A stop is a broker order, not an exchange order.** Your broker's server watches the last price and then sends an order. The stop depends on
  the broker's uptime and on the order type it sends (limit at your price, or a market-style order). If it sends a limit at the stop price, a fast fall
  leaves it unfilled.
- **Prices must sit on the tick grid.** At Rp100 one tick is 1.0%; at Rp199 it is 0.5%; at Rp500 it is 1.0%; at Rp1,999 it is 0.25%; at Rp5,000 it is 0.5%
  (arithmetic from the table). A tight stop on a Rp100 stock moves in steps of 1%.
- **A stock locked at ARB cannot be sold below the limit.** Orders below the lower limit are rejected, so a stop sell joins the queue at the
  limit price with time priority. If bids are thin it does not fill (mechanism; Ajaib and HeyGoTrade describe such queues, none measured). The next session the reference price is the ARB close and the stock can
  fall by the limit again. Illustration: three ARB days at 7% a day is 1 - 0.93^3 = 19.6% from the starting close. A stop on a daily bar can therefore
  cost far more than 1R even though the ARB limit is 7%.
- **Gaps fill at the auction price.** An open below the stop is filled at the opening auction price, not at the stop.
- **Stop on close.** The close is a pre-closing auction print (16:00 to 16:01:59). Orders are frozen from 15:56, so a closing-based stop cannot be
  placed with knowledge of the close. The exit is the next open, or the post-trading session at the closing price if a counterparty exists (not measured).
- **Halt and suspension.** No fills during a halt. Queued orders usually survive a halt. A single-stock suspension may cancel them (one source).
- **FCA stocks** can exit only at one of five auction matches, with a 10% limit and a Rp1 floor. They fall much further than regular-board stocks.
- **Rp1 to Rp49 stocks** exist since 28 Sep 2026. A one-tick move there is 2% to 100% of the price. Keep them out of tests unless a liquidity filter removes them.

### What each rule means for a limit entry
- A buy limit below the market fills only when sellers come down to it. Price-time priority applies. It is not filled by a bid that does not trade.
- **ARA lock:** a stock at its upper limit has a queue of buyers. A new buy limit sits behind it. A breakout day that closes at ARA is not
  a day a next-day buy can be assumed to fill.
- **Pre-opening:** orders entered 08:45 to 08:55 can be changed until 08:56. After that they cannot be withdrawn or amended until the match. The
  opening price is an auction price with indicative equilibrium price and volume shown for LQ45 stocks.
- **Cost of the tick.** The measured round trip of about 1.3% includes one tick of slippage each way at the median stock (above). A limit entry that
  waits a tick or two for a better fill is giving up that same amount in missed trades ([[Breakout Entry Timing and Failed Breakouts]]).

### Rules a backtest could code (no lookahead: all use the previous close and bars closed at decision time)
1. **Limit table by date.** Apply the ARA and ARB limits in force on each date, computed from the previous close and snapped to the tick grid (ARA down, ARB up).
2. **Tick rounding.** Round stop prices down, buy limits down and sell limits up to the tick of the previous close's band.
3. **Gap fill.** If the open is beyond a stop, fill at the open. If the open is beyond a limit entry on the favourable side, fill at the open.
4. **Lower-limit lock.** If a bar's low reaches that day's ARB price, count a stop sell as not filled on that bar. Exit at the first later open above that day's ARB price.
   This is conservative: OHLC cannot tell a locked bar with no bids from one that traded at the limit.
5. **Upper-limit lock.** If the open equals the ARA price, treat a next-open buy as not filled. Count these skipped signals and keep their outcome in a separate line.
6. **Board filter.** Exclude FCA (X) and Rp1 to Rp49 stocks, or model exits at auction times only. Say which in the report.
7. **Halt days.** Fill only at the reopen price; no fills during the halt.

### Pitfalls
- A test run before the 2026 rule changes used other ARB limits. Re-run any stop-gap statistic with the limit in force on each date.
- ARB at 7% hides gap risk in 2026 data. If ARB goes back to 35%, 25% and 20% in 2027, single-day gaps can be several times larger.
- Search summaries of IDX press releases disagree on dates by a day. Confirm with the IDX circulars before relying on one date.

### What this means for Edgewise
The stop in a daily backtest is an assumption about a broker order and a continuous market. On IDX it is a broker order that cannot sell into a
locked lower limit, fills gaps at the opening auction, and sits on a tick grid that is 0.2% to 2% of the price. With ARB at 7% the one-day loss is
capped, but a multi-day lock is not, and the cap may widen on 2027-01-01. Before changing any stop width or entry rule, add the lock, gap and tick
rules above so the test does not credit fills that a real order would not get. The 2026 market (three index halts, the index at 5,393.92 on 16 Oct
open against 8,320.56 on 28 Jan close) is a high-stress regime for any stop-gap statistic taken from recent months.

### Sources
- BCA Sekuritas, trading mechanism: https://bcasekuritas.co.id/en/help/faq/equities-trading-mechanism (read 2026-12-05)
- Katadata, ARB and minimum price, 2026-09-21: https://katadata.co.id/finansial/bursa/6ab10d458e4d5/bei-ubah-aturan-auto-rejection-batas-arb-makin-lebar-jadi-35-mulai-2027 (read)
- EmitenNews, 2026-09-23: https://emitennews.com/news/bei-ungkap-alasan-pencabutan-arb-asimetris-15-mulai-1-januari-2027 (read)
- Kumparan, 2026-10-19: https://kumparan.com/kumparanbisnis/bei-ubah-batas-arb-jadi-7-persen-mulai-hari-ini-berlaku-hingga-akhir-2026-28P4aGw5igR ; Stockbit Snips, 2026-10-19: https://snips.stockbit.com/stockbit-research/bei-kembali-ubah-batas-arb-kini-jadi-7-untuk-seluruh-saham-dengan-harga-di-atas-rp10/lembar ; Pintar Saham: https://pintarsaham.id/bei-sesuaikan-batas-bawah-auto-rejection-efek-bersifat-ekuitas/ ; The Econopost: https://www.theeconopost.com/bei-pangkas-batas-arb-jadi-7-mulai-19-oktober-2026-antisipasi-volatilitas-pasar/ (all read)
- IDX press releases (HTTP 403, summaries seen in search only): https://www.idx.co.id/id/berita/siaran-pers/2732 ; https://www.idx.co.id/en/news/press-release/2734
- Stockbit Snips, FCA, 2026-09-17: https://snips.stockbit.com/investasi/apa-itu-fca-cara-kerja-full-call-auction-saham-di-bei ; Feastin, 2026-09-27: https://www.feastin.id/bei-perbarui-aturan-papan-pemantauan-khusus-full-call-auction/ (read)
- Periskop, halts, 2026-10-16: https://periskop.id/pasar-modal/20261016/trading-halt-ihsg-tiga-kali-pada-2026-msci-kembali-guncang-bursa ; Media Indonesia, halt rules: https://mediaindonesia.com/ekonomi/854845/apa-itu-trading-halt-definisi-penyebab-dan-aturan-terbaru-bei-2026 (read)
- Stockbit Snips on stop loss and auto order: https://snips.stockbit.com/investasi/perbedaan-stop-loss-cut-loss-dan-trailing-stop ; https://snips.stockbit.com/investasi/auto-order-solusi-trading-saat-sibuk-beraktivitas ; MOST: https://www.most.co.id/bantuan/Fitur_Auto_Order (search summary)
- Non-cancellation period: https://investasi.kontan.co.id/news/ingat-bei-akan-terapkan-periode-non-cancellation-mulai-15-desember-2025 ; https://www.bareksa.com/berita/saham/2025-12-11/jangan-salah-input-bei-terapkan-aturan-baru-order-saham-kini-dikunci-di-jam-tertentu/amp (search summary)
- Price limit research: Kim and Rhee 1997, *Journal of Finance* 52(2), 885-899, price limits on the Tokyo Stock Exchange support volatility spillover, delayed price discovery and trading interference (https://econpapers.repec.org/RePEc:bla:jfinan:v:52:y:1997:i:2:p:885-99, abstract summary); no IDX study found.


## 2026-12-05: buy stops on paper, two facts measured (D-165)
- **Paper fills sit one tick above the order.** The paper broker rounds IDX slippage up to the next tick on every
  market and stop fill; the backtest charges 0.10%. On 7 replayed buy-stop fills the gap was 0.044R a trade (median
  0.033R, largest 0.080R). A forward test should be read against its backtest with that gap in mind. Related:
  [[Breakout Entry Timing and Failed Breakouts]].
- **No intraday bars on exchange holidays.** Yahoo has no hourly bar for IDX:BBCA on the same 18 weekdays of 2026 that
  have no daily bar (2026-01-05 to 2026-12-04). A stock that does not trade for a whole session has no bars either.
  So trading days can be counted from the bars, in the backtest and on paper alike. Not checked for 1-minute and
  5-minute bars: no holiday falls inside the 59 days Yahoo keeps.

## 2026-12-06: intraday bars on a closed day, measured where it could be (D-171)
- No IDX holiday sits inside Yahoo's 5-minute window (BBCA, 2026-10-12 to 2026-12-04: 40 sessions, 40 daily bars), so
  the 1-minute and 5-minute check on an IDX holiday waits for 2026-12-25.
- Same source, NASDAQ: Thanksgiving 2026-11-26 has no 1-minute and no 5-minute bar (AAPL). The day after is a half day
  with 210 one-minute bars.
- A daily bar is stamped 00:00 UTC. That is the same day in Jakarta and the evening before in New York, so counting
  sessions from a daily bar's stamp is right for IDX and a day early for US stocks.
