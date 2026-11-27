---
type: market
market: idx
tags: [market, idx, stock-analysis, reference]
status: draft
source: claude
updated: 2026-11-25
---
# IDX Stock Analysis Metrics

How to read every figure on an IDX per-stock page of the IPOT kind (Rassam's BUMI screenshots, 24 Nov 2026 close),
what it is worth for a decision, and what to show instead where the app's number is wrong. Which figures a free
source can fill: [[IDX Stock Analysis Sources]]. Market rules: [[IDX]]. Worked numbers are BUMI, 24 Nov 2026, from
the exchange's own daily summary unless named otherwise.

Units: 1 lot = 100 shares. **Value = lots x 100 x price** (257,235 lots x 100 x 136 = 3.5B, checks against the app).

## 1. Order book
- **Bid / offer queue.** Resting limit orders, best price first. Lot = queued size, Freq = number of orders.
  *Reading:* a thick bid a tick under the last price is support only while it stays; queues are cancelled freely
  (IDX allows cancellation except in the auction no-cancel windows, see [[IDX]] trading hours), so a large queue can be
  a decoy. Big lots with few orders = one or two large players; big lots with many orders = crowd.
  *Pitfall:* free data has only the **closing best bid and offer** (BUMI 24 Nov: 129 x 103,206 lots vs 130 x 164,318
  lots). Never draw a depth ladder from it.
- **OBI (order book imbalance).** OBI = (Σ bid lots − Σ offer lots) / (Σ bid lots + Σ offer lots) over the top N
  levels, from −1 (all offer) to +1 (all bid). IPOT's N and timing are not stated. BUMI closing level 1: −0.228.
  *Reading:* short-horizon pressure only; meaningless after the close and easy to spoof. *Pitfall:* comparing OBIs
  computed over different N.
- **ARA / ARB (auto-rejection upper / lower).** Orders outside [ARB, ARA] are rejected. ARA = prev x (1 + a) rounded
  **down** to the tick grid, ARB = prev x (1 − b) rounded **up**. In force on 2026-11-25 (regular market): Rp15 to 200:
  ARA 35%, ARB 7% (Kep-00157/BEI/10-2026, 19 Oct to 31 Dec 2026; sources: Bisnis.com 2026-10-19
  https://market.bisnis.com/read/20261019/7/2013651/bei-pangkas-batas-auto-rejection-bawah-arb-jadi-asimetris-7 ,
  InvestorTrust https://www.investortrust.id/market/119705/mulai-hari-ini-bei-tetapkan-batas-arb-saham-7 , checked
  2026-11-25; the full band table and the Rp11 to 14 exception are in [[IDX]]). Two outlets (Tirto, Kabarbursa) cite
  the decree as Kep-00158: the number is (unverified); the 7% is not in doubt. Katadata reports the ARB widening to a
  symmetric band from 2027-01-01
  (https://katadata.co.id/finansial/bursa/6ab10d458e4d5/bei-ubah-aturan-auto-rejection-batas-arb-makin-lebar-jadi-35-mulai-2027).
  **Why the app shows +34.9% / −7.0% at 129:** 129 x 1.35 = 174.15 rounds down to 174 (+34.88%); 129 x 0.93 = 119.97
  rounds up to 120 (−6.98%). Tick is Rp1 below Rp200. The asymmetry is the temporary rule, not an app error.
  *Reading:* at the ARB the queue is all offers and you cannot sell lower: exits fail. A stop near the ARB is a stop
  that may not fill for days. *Pitfall:* the bands change often; read them from `config/markets.yaml`, never hard-code.
  Full-call-auction (special monitoring board) stocks have their own price limits (unverified, not checked).

## 2. Trade flow
- **HAKA / HAKI.** HAKA (hajar kanan) = a buyer takes the offer: an aggressive buy, done at the offer price. HAKI
  (hajar kiri) = a seller hits the bid: an aggressive sell, done at the bid. Net aggression = HAKA value − HAKI value.
  In the pressure panel **session net = done at offer − done at bid** (311.4B − 364.9B = −53.5B, checks).
  *Reading:* who was in a hurry. A falling price on HAKA dominance = buyers absorbed by a seller (supply); a flat
  price on HAKI dominance = a buyer absorbing (demand). *Pitfall:* the app shows two totals for the same day, −53.5B
  (pressure panel) and HAKI −72.0B (Trade Flow); likely different scopes (board, or the auctions). Pick one definition,
  state it, never mix. Needs trade-by-trade data with the aggressor side: **not free**. Edgewise's 1-minute tick-rule
  estimate gave −102.4B for 24 Nov, far from both: label any stand-in "estimate, not HAKA/HAKI".
- **Accumulation / distribution (Net A/D).** IPOT's formula is not published ("Dist 21.3B" on 24 Nov). A public,
  reproducible stand-in is the Chaikin money-flow family: CLV = ((C − L) − (H − C)) / (H − L), A/D += CLV x volume,
  already used in the [[IDX Daily Brief]]. *Pitfall:* it uses only the bar's shape, not who traded; it did not predict
  returns in Edgewise's tests ([[IDX Brief Picks]]).
- **Done by price (buy/sell pressure ladder).** Volume traded at each price, split by aggressor side. List columns:
  B.Lot / S.Lot / T.Lot, B.Freq / S.Freq / T.Freq. *Reading:* prices where heavy volume was done are where many
  holders' cost sits (support/resistance next time); see [[Volume Profile]] and [[Position Cost Distribution]].
  *Pitfall:* the app's "B."/"S." labels did not obviously match the left/right colours; verify before naming.
- **Value pace.** Today's cumulative value against the same time on recent days. Edgewise can build it from Yahoo
  1-minute bars (Yahoo misses the 09:00 bar's volume on IDX and the closing auction, see [[Data Sources]]).

## 3. Brokers ("bandarmology")
- **Broker summary.** Per broker for one stock and period: buy lots/value, sell lots/value, net lots (N.Lot), net
  value (N.Val), average buy price B.Avg = buy value / (buy lots x 100). Filters: investor (all / foreign / domestic
  client), board (RG regular, TN cash, NG negotiated). *Reading the practice:* traders follow "bandar" (a dominant
  party) by watching a few codes net-buy for days at rising average prices. *Pitfalls:* a broker code is thousands of
  clients (XL = Stockbit, PD = Indo Premier, YP = Mirae Asset carry mostly retail); NG trades are pre-arranged blocks;
  one fund can split across codes; broker codes were hidden from the live feed for a period (Tempo,
  https://en.tempo.co/amp/1537421/idx-broker-code-removal-policy-deemed-good-for-market-behavior , not opened).
  **Evidence that broker-code flow predicts returns: no measured evidence found** (searched 2026-11-25). The closest
  studies are investor-level, on old Jakarta Stock Exchange transaction data (sample years not checked; read from
  abstracts only): Dvořák (2005, *Journal of Finance* 60(2) 817-839,
  https://ideas.repec.org/a/bla/jfinan/v60y2005i2p817-839.html): clients of local brokerages had a short-lived
  (intraday to intramonth) edge, clients of global brokerages picked better long-term winners; Agarwal, Faircloth, Liu,
  Rhee (2009, *Journal of Financial Markets* 12(1) 32-53, https://econpapers.repec.org/RePEc:eee:finmar:v:12:y:2009:i:1:p:32-53):
  foreigners' underperformance came from non-initiated orders. Neither tests following top net-buy codes. Edgewise's
  own test: foreign net buying over 5 or 20 sessions did not predict the next 1 to 10 sessions (rank correlation
  −0.02 to +0.01; D-038, [[2026-11-24 IDX Brief day-by-day]]). Treat broker flow as context, never as a trigger,
  until a backtest says otherwise. Per-stock broker data is **not free** (D-051).
- **Broker codes.** `config/idx_brokers.yaml` (88 members from IDX, 2026-11-25). **SS is Supra Sekuritas Indonesia;
  Samuel Sekuritas is IF.** The ownership type (foreign / domestic / BUMN) is not published by IDX; IPOT's colours are
  recorded as an observation only.
- **Broker waterline.** Scatter: x = a broker's average price today, y = its net value; vertical line = close.
  Quadrants: net buy below close "deep value anchor" (in profit), net buy above close "stranded on high tide" (under
  water), net sell above close "surfacing profit", net sell below close "drowning exit". *Reading:* many stranded
  buyers = overhead supply if price stays below their cost; many profitable sellers = distribution into strength.
  *Pitfall:* one day's average says nothing about the clients' real cost; needs per-broker data (not free).
- **Broker flow lines.** Cumulative net per chosen broker over a window against price. Same limits as above.

## 4. Foreign flow
- Foreign buy / sell / net per stock per day from the exchange's summary, in **shares**; rupiah = shares x close is a
  proxy (BUMI 24 Nov: 88.9B / 146.3B vs the app's 88.6B / 148.2B at traded prices). % of total = foreign buy / one-sided
  value (88.6 / 676.3 = 13%). Foreign vs domestic: domestic buy = value − foreign buy, domestic sell = value − foreign
  sell; the app's "total value" counts both sides (2 x value).
- *Reading:* foreign share of trading separated stocks in Edgewise's test (lowest tenth lost 2.3% over 10 sessions vs
  +0.5% for the highest): a reason to avoid retail-only names, not a signal. Net foreign flow did not predict the
  stock. For the index, a day of foreign net buying above 3% of value was followed by an up day 55.8% of the time vs
  50.9% after net selling (D-038).
- *Pitfalls:* regular market vs all markets differ (news totals disagree by up to 10%); "foreign" = foreign-domiciled
  accounts, which include Indonesians trading through offshore vehicles (inferred, unverified); no intraday foreign data.

## 5. Price performance
- Ranges, key levels and session snapshot are arithmetic on daily bars. Return over a period = last / reference − 1;
  use split- and rights-adjusted prices (`Previous` back-adjustment in `brief/data.py`) for anything older than the
  last corporate action. *Pitfall:* **the app's date labels are one day early** (see section 9).

## 6. Ownership
- **Free float (IDX definition).** IDX publishes % free float and the number of shareholders per company each
  quarter, from the companies' monthly registry reports, under Rule I-A as amended by Kep-00045/BEI/03-2026; the
  required minimum in the 30 Sep 2026 file is 15% for most companies (12.5% for some). BUMI: 41.44% (31 Mar 2026),
  **43.11%** (30 Sep 2026), complying. The exact list of holdings Rule I-A excludes (controller, affiliates, ≥5%,
  insiders, treasury) was not read from the decree: (unverified). The index free-float ratio (LQ45/IDX80 files,
  BUMI 0.4309) and `WeightForIndex` / listed shares (160,082,687,521 / 371,335,392,068 = 43.11%) agree.
  *Reading:* low free float = small supply that can be pushed around (ARA streaks, pump risk) and index exclusion
  risk; a falling free float with rising controller holdings = insider accumulation or a coming squeeze-out.
- **SID count (number of shareholders).** In the same IDX file, from KSEI: BUMI 590,794 (31 Mar) → 545,469 (30 Sep).
  *Reading:* a fast rise in holders while price falls = retail catching a falling knife; a falling count with a
  rising price = stock moving to fewer, larger hands. Quarterly only from IDX; monthly needs the registry PDFs.
- **Concentration.** Top holder %, top-N %, and controller-group % using the `CONTROLLER_OR_AFFILIATE` flag of the
  monthly >1% file. BUMI: controller Mach Energy 45.78% + affiliates UBS Switzerland 4.15%, Treasure Global 3.18%,
  Glas Trust 2.08% = **55.19%** controller group; total >1% = 60.18%. Herfindahl over >1% holders is a one-number
  summary. *Reading:* high concentration = governance risk and thin real float, also tender-offer optionality.
- **Investor-type mix (KSEI monthly).** Domestic / foreign x corporate, individual, mutual fund, pension, insurance,
  securities firm, etc. BUMI 30 Oct 2026: domestic 117.1B shares (31.5%; individuals 92.1B = 24.8%), foreign 254.2B
  (68.5%, of which Mach 170B). *Reading:* a retail-held float (individuals) tends to be momentum-driven.

## 7. Analyst consensus quality
Count, distinct firms, age of the newest note, spread of targets, and conflicts. BUMI in the app: 4 notes from 2 firms
(3 from Samuel), all target 300, newest 6 weeks old: **thin and stale**. Yahoo: 2 opinions, 311.27. Rules: under 3
distinct firms = no consensus; identical targets = probably one model copied; a note older than the last quarterly
filing is stale; a firm that underwrote the company's bonds or rights is conflicted (check the prospectus, not done
here). Edgewise should show count, firms, newest date and dispersion beside any average, never the average alone.

## 8. Fundamentals, valuation and the cash checks
- **Currency first.** BUMI reports in **USD** (IDX xlsx sheet 1000000). Any IDR figure is a conversion. The app's IDR
  numbers imply 16,846 to 17,856 IDR/USD depending on the line; Yahoo IDR=X was 18,310 on 2026-11-25. Growth rates
  computed in IDR include the currency move (Q2 revenue YoY: 44.92% in the app vs **36.4% in USD**, 449.1 vs 329.2M).
- **Quarter = YTD − previous YTD**; **TTM = last full year + current YTD − prior-year YTD.** Filings are year-to-date.
- **Valuation.** P/E = price / (TTM profit to owners of the parent ÷ shares). P/B on **equity to the parent** (BUMI
  1,664.9M USD, not total equity 2,950.8M). EV = market cap + interest-bearing debt + **non-controlling interest** −
  cash. BUMI's NCI is 1,285.9M USD = 44% of total equity (KPC is 50.99% owned per the IDX profile), so an EV without
  NCI understates it. EV/EBITDA needs D&A: BUMI books depreciation in cost of revenue and Yahoo's D&A line is ~0.4M a
  quarter, so take D&A from the cash-flow notes or show EV/EBIT instead.
- **Cash backing.** CFO / net income (below 1 for long = earnings not turning into cash); FCF = CFO − capex, shown with
  both parts; financing inflow funding investing outflow = growth on borrowed money. BUMI H1-2026 (IDX xlsx): CFO
  −64.8M USD, PP&E payments 69.7M, profit to parent 58.85M: **profit not cash-backed**.
- **Solvency.** Interest-bearing debt, not total liabilities: BUMI 30 Jun 2026 bank loans 19.6M current + 315.1M
  long-term, bonds 35.8M + 201.8M (IDX xlsx); Yahoo `Total Debt` 733.0M includes other lines. Debt / equity, net debt /
  EBITDA, current ratio (Yahoo 1.29, app 1.29).

## 9. Corporate actions and their effect on a plan
- **Cash dividend:** cum date = last day to buy and still get it (regular market); ex date = price opens lower by about
  the dividend; recording date (DPS) and payment date follow. A stop just under the cum price is hit by the ex-date
  drop with no real signal. BUMI: last dividend ex 20 Jun 2012 (14.31).
- **Rights issue (HMETD):** theoretical ex-rights price TERP = (P x N + S x n) / (N + n), N old shares, n new at
  subscription price S. Not taking up rights = dilution; the price usually drifts toward TERP before ex. Warrants
  dilute on exercise.
- **Splits / reverse splits:** adjust history; lot value changes, so liquidity and tick math change.
- **RUPS (shareholder meetings):** agenda (dividend, rights, board change, buyback) is the catalyst; recording date
  for attendance is earlier. BUMI: RUPS Tahunan and RUPS LB on 18 Jun 2026.
- **Public expose:** at least annual (Rule I-E: unverified). BUMI's were 29 Nov 2022, 6 Dec 2023, 11 Dec 2024,
  1 Dec 2025: one is likely due within weeks (none in the IDX calendar for Nov 2026). Event risk for a swing plan.
- **Quarterly filing date:** BUMI's Q3-2026 is not filed yet (plan disclosed 30 Oct 2026, limited review). Earnings
  inside the holding period = gap risk; size down or wait.

## 10. Everything else that can move the stock or the plan (checklist)
| Check | Free source | How it changes the plan |
|---|---|---|
| Sector / commodity driver (BUMI: thermal coal; Newcastle price, China/India demand, DMO and royalty policy) | Newcastle futures: no free scripted source found (Yahoo `MTF=F` empty; ESDM HBA page is script-rendered, not parsed). News: `news.search`. Policy: ESDM releases | coal down = earnings risk regardless of chart; trade smaller or need a stronger setup |
| Index membership and rebalance dates | IDX index evaluation files (row 18 of the sources note): BUMI is in LQ45 (weight 1.62%) and IDX80 after the 18 Nov 2026 incidental review. Major reviews effective first trading day of Feb, May, Aug, Nov, announced about a week before. MSCI/FTSE: their own announcements (not checked) | inclusion/exclusion = forced flows near the effective date; avoid holding a deletion candidate into it |
| Special notation, special monitoring board (full call auction) | IDX rows 9 and 10 | a notation or FCA board = gap and liquidity risk; long-only, smaller, or skip. BUMI: none |
| UMA and suspension history | IDX rows 11 and 12 | a recent UMA often precedes a suspension; a suspension freezes the position. BUMI: none since 2024 |
| Liquidity and spread in ticks | daily value (row 2); spread from closing bid/offer | size so the position is a small share of daily value; at BUMI 129 one tick = 0.78%, so the round trip with fees (0.15% + 0.25%) and one tick each way ≈ 1.95% |
| Lot, tick, fees, settlement, ARA/ARB | [[IDX]] (verified 2026-11-24) | stop and target must sit on the tick grid and inside the bands |
| IDR/USD | Yahoo `IDR=X` | USD earners (BUMI) gain in IDR when the rupiah weakens; USD debt hurts IDR earners |
| Group / controlling-shareholder links | IDX >1% file (controller/affiliate flags), IDX profile (subsidiaries, affiliated directors), disclosures | BUMI: Bakrie names on the board (Adika Nuraga Bakrie, president director; Adhika Andrayudha Bakrie, commissioner) and PT Bakrie Capital Indonesia 1.18%; the Salim-group link of Mach Energy is (unverified). Group news moves all its tickers (the IDX profile lists listed investees PT Bumi Resources Minerals Tbk 20.09% and PT Darma Henwa Tbk 12.44%) |
| Debt maturities | IDX profile bonds + IDX xlsx borrowings | a maturity inside the plan window with weak cash = refinancing or rights-issue risk. BUMI: bonds due 2028-07-08 and 2030-07-08 |
| Dilution history | IDX issued history (incomplete), Yahoo shares, disclosures | serial issuers keep diluting; discount any target |
| Peer set | same IDX-IC sub-industry (profile `SubIndustri`, e.g. "Produksi Batu Bara") | relative valuation and relative strength vs 3 to 5 peers |
| Disclosure feed (keterbukaan informasi) | IDX announcements (row 6) | read material-information, acquisition and "penjelasan" (exchange query) notices before entering. BUMI 2026: acquisitions of Loyal Metals (7 Sep) and Mount Margaret (26 Oct) |

## 11. Data quirks in the app and what Edgewise shows instead
| Quirk | Show instead | Source |
|---|---|---|
| "Shares Outstanding 115.39B" is not the share count (371.3354B); "Free Float 31.08%" matches no IDX figure | Listed shares 371,335,392,068 and IDX free float 43.11% (30 Sep 2026) with its date; label index free-float ratio separately | IDX stock summary `ListedShares`; IDX free-float file; LQ45 file |
| Date labels one day early (e.g. 25 Oct 2026, a Sunday) | Exchange session dates from the IDX `Date` field, Jakarta date; ties: show every date or the first | IDX stock summary / trading info |
| EBITDA 818B inconsistent with EV/EBITDA 21.76 | EBIT and D&A shown separately, D&A from the cash-flow statement; EV with NCI; if D&A is unknown show EV/EBIT, not EV/EBITDA | IDX xlsx; Yahoo quarterly with the D&A warning |
| FCF −2,100B ≠ CFO − capex (−35 − 2,651) | CFO, capex, FCF = CFO − capex, all TTM by the YTD rule, in the reporting currency | IDX xlsx (YTD) for the current year, Yahoo for history |
| Total liabilities = "total debt" (29,323B); "short-term debt" = current liabilities, "long-term debt" = non-current liabilities | Interest-bearing debt (bank loans + bonds + leases), payables separate; net debt = that − cash | IDX xlsx balance sheet lines |
| Two aggression totals (−53.5B vs −72.0B) | One stated definition; since no free aggressor data exists, show "not available" or a labelled estimate | none free |
| Margins labelled "Quarter" equal TTM | Label the period of every ratio | computed |
| Growth in IDR for a USD reporter | Growth in the reporting currency; IDR only as a converted display with the rate and date | IDX xlsx currency field |

## 12. Earnings quality, stress checks and the action table (added 2026-11-26, D-077)
The Stock analysis tab now runs the tests the two "Road to Bagger" memos run by hand ([[Analyst Report Playbook]]).
Code: `edgewise.research.quality`; the fields are `quality` and `bands` in `research.stock`.

| Field | Formula | Read it as |
|---|---|---|
| Profit from outside operations | (pre-tax profit - operating profit) / pre-tax profit, newest fiscal year | under 25% is normal; 50% or more means the P/E is not usable |
| One-off items | Yahoo's "unusual items" line | a debt cancellation, an asset sale; pre-tax profit is shown without them |
| P/E on core profit | market value / profit without one-off items | "none" when the core profit is a loss |
| Liabilities / market value | total liabilities / market value | over 2x the share is a thin slice behind the lenders |
| Cash / short-term bills | cash / current liabilities | under 5% is a flag |
| Debt-adjusted EV / EBITDA | (market value + debt + minorities - cash) / EBITDA without one-off items | over 15x is a flag |
| Years to repay debt | total debt / free cash flow | over 10 is a flag |
| Interest cover | operating profit / interest expense | under 1.5x is a flag |
| Altman Z'' | 3.25 + 6.56 X1 + 3.26 X2 + 6.72 X3 + 1.05 X4 | distress under 1.1, safe over 2.6; never read alone |
| Readiness checklist | 1 to 5 per dimension, equal weights | a reading aid; not tested against returns ([[Bagger Readiness Score]]) |
| Action by price band | 60- and 250-session low and high, 20- and 50-session averages, closed bars | what to do in each price range; not a trade plan ([[Scale-In and Stop on Close]]) |

Quirks: banks have no operating-income line, so the outside-operations and stress checks are skipped for them. Yahoo
has no statements for some small stocks (INOV on 2026-11-26): the panel is then absent and the tab says so. Yahoo's
operating income can differ from the company's own figure (VIVA FY2025: Rp5.65B against Rp25.67B in the annual
report); the one-off figure matched (Rp1.27T).
