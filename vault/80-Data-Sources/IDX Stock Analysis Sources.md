---
type: system
tags: [data, idx, stock-analysis]
status: draft
source: claude
updated: 2026-11-25
---
# IDX Stock Analysis Sources

What a free source can fill on a per-stock page modelled on the IPOT BUMI screens (Rassam's 36 screenshots of
2026-11-25, data as of the 24 Nov 2026 close). Every row was checked with a **real request on 2026-11-25** for BUMI
(BBRI as a second check where noted). Raw responses: `data/cache/stock_analysis_probe/` (git-ignored; `_log.tsv`
lists every request). How to read each figure: [[IDX Stock Analysis Metrics]]. Older source notes: [[Data Sources]], [[IDX]].

**Access rule used:** `www.idx.id` (the exchange's public site; `www.idx.co.id` refuses scripts with 403), plain GET,
client named "Edgewise", no login, no forged headers, at most 1 request a second, 56 requests in total, all HTTP 200.
The endpoints are undocumented and their terms were not reviewed by Rassam (same caveat as D-038). Files that the site
links on `www.idx.co.id/Media/...` download from the same path on `www.idx.id/Media/...`.

## The endpoints that worked (all `https://www.idx.id`)
| # | Endpoint | What it returns | Depth / timing seen |
|---|---|---|---|
| 1 | `/primary/TradingSummary/GetStockSummary?length=9999&start=0&date=YYYYMMDD` | every stock that day: prev, open, high, low, close, volume (shares), value, frequency, foreign buy/sell (shares), closing best bid/offer + volumes, listed shares, `WeightForIndex`, non-regular volume/value/frequency, `Remarks` | one day per call; already cached by the brief (D-038, D-051) |
| 2 | `/primary/ListedCompany/GetTradingInfoSS?code=BUMI&start=0&length=1000` | the same fields for ONE stock, newest first | 1,000 sessions in one call (2022-09-21 to 2026-11-24); larger `length` not tried |
| 3 | `/primary/ListedCompany/GetCompanyProfilesDetail?KodeEmiten=BUMI&language=id-id` | profile (address, sector/sub-industry, listing date, board, website, BAE), secretary, directors (`Afiliasi`), commissioners (`Independen`), audit committee, shareholders (>5% + public buckets + insiders), subsidiaries (% held, assets, currency), dividends, bonds/sukuk, bond coupon schedule | current snapshot only. Dividends incomplete: BUMI 6 rows (2008 to 2012), BBRI only 1 row (FY2025); `CashDividenPerSaham` is 0, `CashDividenTotal` is filled |
| 4 | `/primary/ListedCompany/GetFinancialReport?indexFrom=0&pageSize=12&year=2026&reportType=rdf&EmitenType=s&periode=tw2&kodeEmiten=BUMI&SortColumn=KodeEmiten&SortOrder=asc` | the filing's attachments: PDF, `FinancialStatement-2026-II-BUMI.xlsx`, `inlineXBRL.zip`, `instance.zip` | `tw3` 2026 for BUMI: 0 results on 2026-11-25 (see the Q3 note below) |
| 5 | the xlsx from row 4 (`/Portals/0/StaticData/ListedCompanies/.../TW2/BUMI/FinancialStatement-2026-II-BUMI.xlsx`) | the official tagged statements: sheet `1000000` general info (reporting currency **USD** for BUMI), `1210000` balance sheet, `1321000` P&L by function, `1510000` cash flow (direct method) | year-to-date figures (H1), current vs prior period. openpyxl is not installed; a stdlib zip+XML reader worked |
| 6 | `/primary/ListedCompany/GetAnnouncement?kodeEmiten=BUMI&emitenType=*&indexFrom=0&pageSize=200&dateFrom=YYYYMMDD&dateTo=YYYYMMDD&lang=id&keyword=` | disclosures (title in `JudulPengumuman`; `PerihalPengumuman` is cut to 30 characters), PDFs | 112 for BUMI in 1 Nov 2025 to 25 Nov 2026 |
| 7 | `/primary/Home/GetCalendar?start=0&length=9999&range=m&date=YYYYMMDD&code=&lang=id&search=` | the listed-company calendar: RUPS plans/calls/results, public expose plans/materials/results, dividend cum/ex/recording/payment dates, rights (HMETD) dates, bond maturities, buyback reports | 815 items for Nov 2026; `code=BUMI` gave 0 (BUMI has none that month). The page itself uses `range=d`; other ranges not tried |
| 8 | `/primary/ListingActivity/GetIssuedHistory?caType=&dateFrom=YYYYMMDD&dateTo=YYYYMMDD&start=0&length=9999&language=id-id` | additional share listings (split, rights, non-rights, ESOP, bonus, warrant, merger, reverse split...) | 876 rows 2014 to 2026: **incomplete** (BUMI has one row, 2024-12-12 "Tanpa HMETD", 0 shares; its 2014 and 2017 rights issues are missing) |
| 9 | `/secondary/get/ListedCompanies/SpecialNotation/SpecialNotation?Language=&indexFrom=1&pageSize=9999` | current special notations (letter + meaning) | 109 stocks on 2026-11-24, current day only. BUMI and BBRI: none |
| 10 | `/secondary/get/SpecialMonitoringEffects/MonitoringEffectsHistorical?startDate=YYYYMMDD&endDate=YYYYMMDD&View=Table` | special monitoring board: code, criterion number, entry and exit date | 58 rows for 3 years. BUMI: never |
| 11 | `/primary/NewsAnnouncement/GetUma?indexFrom=1&dateFrom=&dateTo=&lang=id&pageSize=9999` | UMA announcements | 1,162 from 2024-01-01. BUMI: none |
| 12 | `/primary/NewsAnnouncement/GetSuspension?indexFrom=1&dateFrom=&dateTo=&pageSize=9999&lang=id&type=` | suspensions (SPT) and lifts (UPT) | 1,901 from 2024-01-01. BUMI: none |
| 13 | `/primary/StockData/GetSecuritiesStock?start=0&length=9999&code=BUMI&sector=&board=&language=id-id` | shares, listing date, board | current |
| 14 | `/primary/ExchangeMember/GetBrokerSearch?name=&option=0&license=&start=0&length=9999` | 88 exchange members: code, name, licence | written to `config/idx_brokers.yaml` |
| 15 | `/primary/TradingSummary/DownloadBrokerSummary?length=9999&date=YYYYMMDD&keyword=BUMI` | the same 88 **market-wide** broker totals; the `keyword` is ignored | confirms D-051: no per-stock broker data |
| 16 | `/primary/list/id/perusahaan-tercatat/data-kepemilikan-saham/?lang=id&start=0&length=9999&year=2026` | file list: daily "Pemegang Saham di Atas 5%" (123 files in 2026), monthly "di Atas 1%" (9), monthly "per Tipe Investor" and "Berdasarkan Klasifikasi Investor" | >1% file of 30 Oct 2026: holder, classification, `CONTROLLER_OR_AFFILIATE`, local/foreign, nationality, scripless + scrip, % |
| 17 | `/primary/list/id/perusahaan-tercatat/free-float-perusahaan-tercatat/?lang=id&start=0&length=9999&year=2026` | free-float compliance files (31 Mar, 30 Jun, 31 Jul, 31 Aug, 30 Sep 2026): market cap, % free float, number of shareholders (SID, from KSEI), minimum required %, deadline, status | quarterly review on the March, June, September, December registry reports; cut-off for Sep 2026 was 29 Oct 2026 |
| 18 | `/secondary/get/StockData/GetStockUploader?typeIndex=LQ45&year=2026&table=stockIndex&locale=id` | index-evaluation announcements with a zip of xlsx (code, free-float ratio, index shares, weight) | 2026: major evaluations effective 2 Feb, 4 May, 3 Aug, 2 Nov; an incidental one effective 18 Nov 2026 |
| 19 | `/primary/list/id/perusahaan-tercatat/laporan-riset-ekuitas/?lang=id&start=0&length=9999&year=2026` | research reports filed with IDX | 25 in 2026, none on BUMI |
| 20 | `/primary/ListedCompany/GetFinancialReport?indexFrom=0&pageSize=12&year=2025&reportType=rda&EmitenType=s&periode=audit&kodeEmiten=BUMI&SortColumn=KodeEmiten&SortOrder=asc` (added 2026-12-04, D-143) | the **annual report** filing: `AnnualReport2025-BUMI.pdf` is a 2-page cover letter; the report is in `-att1…N` parts on `/Portals/0/StaticData/NewsAndAnnouncement/ANNOUNCEMENTSTOCK/From_EREP/…` (`File_Size` reads 0) | BUMI 2025 att2 15.5 MB 514 pages, AYAM att1 24.9 MB 272 pages, BBRI att4 repeats att2; about 3 s to fetch a part; robots.txt 404 |

**Yahoo Finance (`BUMI.JK`, `BBRI.JK`) through yfinance 1.7.0 in `.venv`**, as `src/edgewise/data/fundamentals.py` uses it:
`info`, 5 quarterly statements (BUMI's Q3-2025 income column is missing), 4 annual, `major_holders`, `recommendations`,
`analyst_price_targets`, `calendar`, `dividends`, full daily history, and 7 days of 1-minute bars.

**Refused or empty:** `www.idx.co.id` (403, known). Yahoo `MTF=F` (Newcastle coal futures): no rows. ESDM's coal
reference price page (`minerba.esdm.go.id/harga_acuan`) answered 200 but loads its numbers by script; not parsed.

## Availability matrix
FREE = a free source gives the figure. PARTIAL = part of it, or a stand-in. NONE = only a broker login or paid feed has it.

| Panel / control | Status | Source and fields | Notes |
|---|---|---|---|
| Order book ladder (Freq/Lot/Bid/Offer, 10 levels, live) | **NONE** | only the **closing best bid/offer** (row 1: `Bid`, `BidVolume`, `Offer`, `OfferVolume`, shares) | BUMI 24 Nov: bid 129 x 103,206 lots, offer 130 x 164,318 lots. One level, end of day, no frequency |
| Order Book metrics: Prev, Open, High, Low, Lot, Val, Freq, Avg, Mkt cap | FREE | row 1/2; Avg = value / (volume) | end of day only; live needs Yahoo (delayed) |
| ARA / ARB | FREE (computed) | prev close + `config/markets.yaml → idx.auto_rejection` + tick table | see [[IDX Stock Analysis Metrics]] |
| OBI | PARTIAL | closing L1 only: (bid vol − offer vol) / (sum) = −0.228 for BUMI 24 Nov | IPOT's depth and time unknown |
| Net A/D, Net Agg, Value Pace (5-day bars) | PARTIAL | stand-ins from bars: Chaikin-type A/D on daily bars; value pace from Yahoo 1-minute bars | IPOT's A/D definition is not public |
| My Queue, Hit, Lot & Freq Changes, Top 3 Queue, Buy/Sell/Order Status | NONE | need a broker account; live execution is OFF in Edgewise | show disabled or paper-only |
| Trade Flow: Accum/Dist intraday | PARTIAL | Yahoo 1m bars + tick rule (`research/pack.py` flow) | estimate, labelled |
| Trade Flow: Aggression HAKA/HAKI | NONE (stand-in PARTIAL) | real split needs trade-by-trade with aggressor side | tick-rule estimate on 24 Nov: −102.4B vs IPOT −53.5B / −72.0B: do not present as HAKA/HAKI |
| Trade Flow: Foreign intraday | NONE | IDX foreign figures are daily only | |
| Periods 1D…5Y on flows | PARTIAL | daily series from row 2 (1,000 sessions) and the cached panel since 2021-11-23 | |
| Broker Summary (per stock, net lot/val/avg, investor All/Foreign/Domestic, RG/TN/NG, 1D…10Y, Net/Freq) | **NONE** | rows 1 and 15 give market-wide broker totals only | the daily ≥5% holder file names the broker/custodian account that holds a ≥5% stake and its day change: a weak, different signal, not flow |
| Below-table Foreign Buy/Sell/Net, Total Value, Total Lot, Average | FREE | row 1/2: foreign shares x close (proxy), value, volume | proxy within 1.3% on 24 Nov (see cross-check) |
| Broker Waterline | NONE | needs per-broker average price per stock | |
| Broker Flow cumulative lines | NONE | same | |
| Buy/Sell Pressure by price (Value/Lot/Freq, Chart/List, Session Net, T Done, T Bid/T Offer) | NONE (stand-in PARTIAL) | Yahoo 1m volume by price is a rough histogram | 24 Nov: Yahoo 1m covers 95.9% of the day's volume; by-price shape differs from IPOT (134: 2.80M lots vs 6.38M) |
| "Bandar Action" gauge | NONE | built on broker summary | |
| Done Detail | NONE | trade-by-trade | |
| Foreign Flow daily table, Net F, Buy F, Sell F, % of total, Last, Chg | FREE | row 2 history: `ForeignBuy`, `ForeignSell` (shares) x close; % = foreign buy / value | rupiah is a proxy (shares x close); IPOT uses traded value |
| Foreign vs Domestic split (Val/Vol), periods 1D…1Y | FREE | domestic buy = value − foreign buy; domestic sell = value − foreign sell | IPOT's "total value" counts both sides (2 x value) |
| Price Performance ranges, key levels, session snapshot, performance path | FREE | row 2 (1,000 sessions, raw prices) + Yahoo full history (adjusted) | for >4 years use Yahoo, and adjust with `Previous` as `brief/data.py` does |
| Target Price: consensus, list by firm and date | PARTIAL | Yahoo: number of opinions, mean/high/low/median target, monthly buy/hold/sell counts; IDX research list (row 19) | no free firm-by-firm list with dates. BUMI: Yahoo 2 opinions, target 311.27 (mean = high = low) |
| Company profile, leadership (8 commissioners, 13 directors), listing details, BAE | FREE | row 3 | IDX itself has the blank 8th commissioner and blank 13th director that IPOT shows |
| Shareholders >1% | FREE | row 16 monthly >1% file (last: 30 Oct 2026) | matches IPOT to the share |
| Shareholders 100% | FREE | row 3 buckets (>5%, treasury, scrip public, scripless public, insiders) + row 16 investor-type file (domestic/foreign x 9 investor types x <5%/≥5%) | |
| Free Float % and SID count | FREE, quarterly | row 17 (%FF, SID count, required minimum, status); index free-float ratio in row 18 and `WeightForIndex` in row 1 | IPOT's monthly chart: monthly registry reports exist as PDFs ("Laporan Bulanan Registrasi Pemegang Efek" in row 6), not parsed |
| Ownership dynamics (monthly changes) | PARTIAL | row 16 monthly files, row 16 daily ≥5% file with day change | build the series by keeping each month's file |
| Corporate actions: dividends | PARTIAL | row 3 (incomplete, totals only), Yahoo `dividends` (ex-date and amount: BUMI 10 payments 2003 to 2012, last 14.31 on 2012-06-20), row 7 for upcoming dates | |
| Corporate actions: rights issue, warrant, split, bonus, reverse split | PARTIAL | row 8 (incomplete), row 7 (upcoming HMETD dates), Yahoo `splits`, row 6 disclosures | |
| Corporate actions: RUPS, public expose | FREE | row 7 (calendar) + row 6 (notices, results) | On Going / All filter: by date |
| Financials: quarterly net income / EPS / revenue table | FREE | row 5 (official, YTD per filing, reporting currency) + Yahoo quarterly | quarter = YTD minus previous YTD |
| Growth snapshot, valuation, per share, solvency, profitability | FREE (computed) | from the statements + price + listed shares | compute in the reporting currency |
| Income statement TTM, balance sheet, cash flow | FREE | row 5, Yahoo | TTM = last FY + current YTD − prior YTD |
| Dividend metrics (payout, yield) | FREE (computed) | Yahoo dividends + EPS | |
| IPOTBuzz social feed | NONE (out of scope) | news: `news.search` already covers Google/Bing RSS + IDX disclosures | |

## Cross-check of the BUMI figures (app vs free source, 2026-11-25)
| Figure in the app | Free source | Result |
|---|---|---|
| Total shares 371.3354B | IDX profile buckets sum 371,335,392,068; `ListedShares` same; Yahoo `sharesOutstanding` same | **match** |
| MACH ENERGY 45.78% (170,000,000,000) | IDX profile and >1% file (controller, foreign, Hong Kong) | **match** |
| Other holders >1% (UBS Switzerland 4.15%, Treasure Global 3.18%, CRIS 2.72%, Glas Trust 2.08%, Bakrie Capital 1.18%, CGS 1.09%) | >1% file of 30 Oct 2026 | **match**; the file also flags UBS Switzerland, Treasure Global and Glas Trust as **affiliates of the controller**: controller group = 55.19% |
| Free float 31.08% (and "Shares Outstanding 115.39B") | IDX free-float file 30 Sep 2026: **43.11%** (31 Mar: 41.44%); LQ45 file: ratio 0.4309, index shares 160,082,687,521 (= `WeightForIndex`); Yahoo `floatShares` 182.3B (49.1%) | **mismatch, not reproduced.** The nearest free figure is KSEI's domestic holdings, 117.1B shares = 31.54% (30 Oct). IPOT's own chart shows about 44%, which matches IDX |
| Q2-2026 net income 605B | IDX xlsx: H1-2026 profit to owners of the parent USD 58.85M; Yahoo Q2 USD 34.7M | figure is USD converted; 605B / 34.7M = 17,435 IDR per USD. Q1 406B / 24.1M = 16,846. **Reproducible only with IPOT's unknown rates** |
| TTM revenue 27,297B | Yahoo four quarters USD 1,613.6M (Q3-2025 = FY2025 − other three) | implied 16,917 IDR/USD. **Consistent, rate unknown** |
| Total equity 52,689B | IDX xlsx USD 2,950.8M (parent 1,664.9M + non-controlling 1,285.9M) | implied 17,856 IDR/USD; the same rate gives the app's common equity 29,728B and liabilities 29,323B. **Consistent** |
| 24 Nov foreign buy 88.6B / sell 148.2B | `ForeignBuy` 688,879,200 sh, `ForeignSell` 1,134,370,200 sh; x close 129 = 88.9B / 146.3B | proxy within 0.3% / 1.3%; the app's figures imply average prices 128.6 and 130.6 (traded value) |
| Foreign net by day 12 to 23 Nov (−8.7, +16.4, −54.9, −14.0, −32.2, −3.2, +5.9, +18.1) | proxy: −8.5, +17.0, −53.4, −13.9, −31.3, −3.2, +5.9, +17.2 | within 1.5B each day |
| 24 Nov OHLC 131 / 136 / 124 / 129, prev 128 | stock summary | **match** |
| Total value 676.3B, total lot 51,793,380, freq 58,534 | `Value` 676,301,304,200; `Volume` 5,179,338,000 sh; `Frequency` 58,534 (= 30,945 + 27,589 in the pressure panel) | **match** |
| 1M foreign buy 1.482T / sell 1.488T, prev 140 | 26 Oct to 24 Nov, 22 sessions, proxy 1.479T / 1.475T, first `Previous` 140 | buy within 0.2%, sell within 0.9% |
| 1M "total value 15.943T" | one-sided value 7.87T; x2 = 15.74T | app counts both sides; 1.3% gap not explained |
| Range dates (145 on 25 Oct, 232 on 7 Sep, 484 on 5 Jan, 117 on 19 Nov, 112 on 5 Nov, 69 on 19 Jun 24) | exchange dates 26 Oct, 8 Sep, 6 Jan, 20 Nov; 112 on 4 and 6 Nov; 69 on 19 and 20 Jun 2024 | **app labels are one day early**, ties take the last occurrence. 25 Oct 2026 is a Sunday |
| ARA 174 / ARB 120 | 129 x 1.35 = 174.15, down to 174; 129 x 0.93 = 119.97, up to 120 | **match** with the rule in force (Kep-00157/BEI/10-2026, see [[IDX]]) |
| Market cap 47.90T | 371,335,392,068 x 129 = 47.902T | **match** |
| Analyst BUY 4, avg 300 | Yahoo 2 opinions, mean 311.27 | **different**; no free firm-level list |
| Broker codes | IDX member list | **SS = SUPRA SEKURITAS INDONESIA**, not Samuel Sekuritas (Samuel is **IF**). The reference note's guess was wrong |
| Bonds | IDX profile: Obligasi Berkelanjutan I BUMI Tahap I 2025 Seri A IDR 48.75B 7% (matured 2026-07-18), Seri B IDR 107.35B 8.5% due 2028-07-08, Seri C IDR 193.9B 9.5% due 2030-07-08, rating idA+ | not in the screenshots |

**BBRI sanity check:** IDX profile and stock summary answer the same way. Share counts disagree by source: profile
buckets 151,559,001,604; `ListedShares` 150,043,411,587; Yahoo 149,868,025,035 (0.59% treasury in the profile). Yahoo
has 21 opinions for BBRI (target mean 3,440) against 2 for BUMI. BBRI reports in IDR, so Yahoo's ratios are usable;
BUMI's are not (next section).

## Quirks found (append-only)
- **Yahoo mixes currencies for USD reporters.** BUMI's `financialCurrency` is USD and its price IDR, so `priceToBook`
  30,999.998, `bookValue` 0.004, `enterpriseToEbitda` 257,246 and `enterpriseValue` 47.9T (IDR market cap + USD debt)
  are meaningless. `src/edgewise/data/fundamentals.py` passes them through unchanged. Compute ratios from statements
  converted at a stated rate, or keep them in USD.
- **Yahoo has no "Operating Cash Flow" row for direct-method filers** (BUMI): the line is
  `Cash Flowsfromusedin Operating Activities Direct`. `fundamentals.py`'s `CASH` list misses it.
- **Yahoo's D&A for BUMI is 0.4M USD a quarter** because depreciation sits in cost of revenue; EBITDA from Yahoo is
  then about EBIT. `info.ebitda` 186.2M and the sum of quarterly `EBITDA` rows 278.8M also disagree.
- **TTM cash flow differs by source:** CFO TTM from Yahoo quarters +2.6M USD (= `info.operatingCashflow`); capex
  TTM 201.6M (Yahoo) vs IDX H1-2026 PP&E payments 69.7M (Yahoo H1 104.9M); FCF `info` −113.1M vs CFO − capex −199M.
  Show components, not one FCF number.
- **IDX profile dividends are incomplete and per-share is 0**; derive per share = total / shares then, or use Yahoo.
- **GetIssuedHistory is incomplete** (BUMI rights issues 2014 and 2017 absent).
- **Q3-2026 BUMI not filed yet on 2026-11-25:** BUMI disclosed on 2026-10-30 "Rencana Penyampaian Laporan Keuangan
  Kuartal III 2026 Ditelaah secara terbatas" (limited review). Yahoo's next earnings date: 2026-11-25. The filing
  deadline for a limited-review quarter (end of the second month, 30 Nov 2026) is **(unverified)**.
