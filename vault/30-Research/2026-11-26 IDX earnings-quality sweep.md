---
type: research
status: draft
market: idx
tags: [research, idx, fundamentals, earnings-quality, screen]
source: claude
updated: 2026-11-26
---
# IDX earnings-quality sweep: which liquid stocks have a profit you can use (2026-11-26)

The test the two "Road to Bagger" memos run by hand ([[Analyst Report Playbook]]) was run by code on every liquid
IDX stock: where the profit came from, and how large the claims ahead of the shareholder are
([[Earnings Quality]], [[Balance Sheet Stress]]).

## Verdict
- **Four liquid stocks show a reported profit that is a core loss** once one-off items are removed: **TPIA, BRPT,
  CUAN, AYAM**. Their reported P/E (TPIA 5.2x, CUAN 15.9x) cannot be used. TPIA, BRPT and CUAN were confirmed in
  the audited statements; AYAM is about break-even on tiny numbers. The first run also listed INDY: the filing did
  not confirm it, and the rule was tightened (a core loss now counts only with a material one-off or an operating loss).
- **The stocks that move the index most are mostly the ones with the weakest profit behind the price.** Of the 15
  stocks that account for 59% of the market's daily variance ([[2026-11-26 IDX sector contribution to index moves]]),
  the seven whose variance share is well above their weight (BREN, TPIA, AMMN, DSSA, BRPT, CUAN, PANI) all fail the
  checks: no core profit, or a core P/E of 28x to 128x. The five that pass (BBCA, BBRI, BMRI, TLKM, ASII) trade at 7x
  to 13x core profit and move the index about in line with their weight.
- **So a day when the IHSG is driven by those seven names says little about the profit-backed part of the market.**
  Read the index move together with the Quant tab's Sectors panel before calling it a market-wide move.
- **34 of 87 scored stocks are graded bad (two or more warnings, or no core profit), 36 carry no warning.** Among
  sectors with at least three liquid stocks, Financials (81%) and Consumer Non-Cyclicals (76%) score highest on the
  checklist; Basic Materials (61%), Infrastructures (62%) and Energy (64%)
  lowest. Those three are also the sectors that move the index more than their size.
- **None of this is a signal.** The checklist has not been tested against later returns (free data has no
  point-in-time fundamentals). It tells you which P/E not to trust and where the leverage is.

## What was measured
- **Universe:** the Brief's liquid list on 2026-11-25 (median traded value of Rp10B a day or more, price Rp100 or
  more): 88 stocks. 87 scored; Yahoo has no statements for UVCR.
- **Data:** Yahoo Finance statements (newest fiscal year, two newest quarters, latest balance sheet, annual cash
  flow), in each company's reporting currency; market value from the exchange's daily file; USD/IDR for dollar
  reporters. Run: `.venv/bin/python scripts/research/idx_quality_sweep.py` (add `--show` to reprint the saved result).
- **Rules:** `edgewise.research.quality.assess`, thresholds as printed in [[Earnings Quality]] and
  [[Balance Sheet Stress]]. Banks are not judged on operating profit or liabilities.

## The lists
| Check | Count | Stocks (largest first) |
|---|---|---|
| Reported profit, core loss (P/E trap) | 4 | TPIA, BRPT, CUAN, AYAM |
| One-off items are half or more of pre-tax profit | 8 | TPIA, BRPT, CDIA, CUAN, PTRO, EMTK, DEWA, AYAM |
| Operations did not earn the profit | 3 | TPIA, BRPT, AYAM |
| Newest two quarters not from operations, or turned to a loss | 8 | CDIA, VKTR, SINI, PSAB, RATU, COIN, AYAM, DOOH |
| Liabilities over 2x market value | 12 | BRPT, ISAT, INKP, EXCL, MEDC, TOWR, JSMR, SMGR, ERAA, INDY, WIFI, KIJA |
| Negative owners' equity | 1 | SINI |
| Interest cover under 1.5x | 14 | TPIA, EMAS, BRPT, CDIA, MDKA, CUAN, EXCL, PTRO, VKTR, CMNT, SINI, SSIA, AYAM, ASLI |
| Altman Z'' in the distress zone | 1 | SINI |
| Associates supply half or more of pre-tax profit | 0 | none (Yahoo carries the line for few IDX companies) |

Three of the flags in full, as the code printed them:
- **TPIA** (reports in USD): FY2025 operating result -USD 592.70M against a pre-tax profit of USD 1.29B; one-off items
  USD 1.98B; without them a core loss of USD 454.24M.
- **CUAN** (USD): one-off items USD 195.71M of a pre-tax profit of USD 149.27M; after debt it costs 97.6x its EBITDA.
- **INDY** (USD): liabilities 4.6x the market value; at last year's free cash flow the debt takes 135 years to repay.

## The index movers against the checklist
| Stock | Share of daily variance | Weight | Checklist | Core P/E | Warnings |
|---|---|---|---|---|---|
| BREN | 12.8% | 3.5% | 21 of 30 | 128.0x | 2 |
| BBCA | 7.1% | 8.1% | 15 of 20 | 12.5x | 0 |
| TPIA | 6.2% | 1.2% | 13 of 30 | none | 5 |
| BBRI | 5.1% | 5.2% | 15 of 20 | 8.1x | 0 |
| AMMN | 4.8% | 2.6% | 16 of 30 | 46.5x | 2 |
| BMRI | 4.0% | 4.2% | 17 of 20 | 6.6x | 0 |
| DSSA | 3.4% | 1.3% | 17 of 30 | 28.0x | 2 |
| BRPT | 2.5% | 0.7% | 12 of 30 | none | 7 |
| TLKM | 2.2% | 2.3% | 22 of 30 | 11.4x | 0 |
| CUAN | 1.8% | 0.4% | 14 of 30 | none | 5 |
| PANI | 1.7% | 0.7% | 20 of 30 | 53.9x | 2 |
| ASII | 1.6% | 2.5% | 25 of 30 | 6.9x | 0 |

DCII, BYAN and MORA are among the 15 movers but are not on the liquid list, so they were not scored.

## Checklist ranking
Highest: LSIP 30 of 30, INDF 27 of 30, BBTN 18 of 20, ICBP, PGAS, AVIA and MAPA 26 of 30, BMRI and BRIS 17 of 20, ASII,
KLBF, TAPG, AALI, PSAB and KETR 25 of 30.
Lowest: EMAS 8 of 30, ASLI 9, AYAM and MDKA 11, INDY and BRPT 12, SSIA, EXCL, INCO and TPIA 13.

## Checked against the companies' own reports (2026-11-26)
Amounts in US$ million unless marked. Sources are the audited FY2025 statements as filed (I read the PDF text), the
INDY news release, and one press report. The sweep's figures are Yahoo's lines.

| Stock | Finding from Yahoo's lines | What the company's report or the press says | Source and date | Verdict |
|---|---|---|---|---|
| TPIA | Operating -592.7; pre-tax 1,294; one-offs 1,980; core loss about 454; profit is a one-off gain | Statement shows "Gain from bargain purchase" 1,868.0 (Aster / ACE deal) inside a pre-tax profit of 1,294.2. Without it pre-tax is -573.8. Tax is a benefit of +153.8, so net profit is 1,448.0 (owners 1,090.1, minorities 357.9). The statement has no operating-profit line; -592.7 is revenue 7,020.0 less materials, depreciation, selling and G&A (my sum matches to the thousand). | [CAP FY2025 statements](https://comsite-s3.s3.ap-southeast-3.amazonaws.com/images/post/CAPConsolidatedFinancialReportFY2025_en_1774500136.pdf), filed 2026-03-26; [Metrotvnews](https://www.metrotvnews.com/read/kELCny2D-perkuat-transformasi-dan-ekspansi-chandra-asri-raup-laba-bersih-usd1-4-miliar), net profit "USD1,4 miliar" | Confirmed. Core loss size is an estimate (about -420 by my sum if the tax benefit is kept) |
| CUAN | Pre-tax 149.27; one-offs 195.71; without them -46.44; core loss about 18; EV 97.6x EBITDA | Pre-tax 149.270 matches. Other operating income of 193.7 holds "Gain on other financial assets" 180.9 and "Gain on bargain purchase" 26.3, less a 11.5 equipment write-off; 180.9 + 26.3 - 11.5 = 195.7, exactly Yahoo's figure. Company operating profit is 239.1 because it counts those gains; without the two gains pre-tax is about -57.9. Net profit 152.0 (owners 134.6). I did not read what asset the 180.9 gain came from. EV/EBITDA needs a market price; not in the statements. | [CUAN FY2025 statements](https://indopremier.com/xdir/news/LAPORAN%20KEUANGAN/2025/q4//CUAN_Q4_2025.pdf), signed 2026-03-30 | Confirmed for the one-offs and the pre-tax loss. EV/EBITDA not verified |
| INDY | Core loss about -3.6; liabilities 1.90B; debt 1.27B; free cash flow about 9.3 | Company FY2025: operating profit 114.4, pre-tax +78.6, net 27.0, owners +6.0. Its "Core EPS" equals EPS (0.0012), so it removes no one-offs and core profit is positive. Year-end 2025 liabilities 1,588.3 and total debt 1,024.3 (excluding accrued interest). The 1.90B and 1.27B are 30 Sep 2026 balances: press on the 19 Nov 2026 public expose says liabilities "USD1,90 miliar" and total debt "USD1,25 miliar". Cash flow: operations 84.1 less Yahoo's capex lines 74.8 = 9.3 (the statement lines match), but the company's own capex headline is 139.0. | [INDY news release](https://www.indikaenergy.co.id/wp-content/uploads/2026/03/260331-News-Release-INDY-Result-FY25-vF.pdf), 2026-03-31; [INDY FY2025 statements](https://www.indikaenergy.co.id/wp-content/uploads/2026/03/INDY-FS-31-Dec-2025-2.pdf); [Kabar Bursa](https://www.kabarbursa.com/market-hari-ini/indy-raup-laba-usd202-juta-bisnis-non-batu-bara-tumbuh-513-persen), Nov 2026 | Core loss: not confirmed. Liabilities and debt: partly (right for Sep 2026, wrong period for FY2025; 9M26 statements not opened). Free cash flow: confirmed by arithmetic, depends on the capex definition |
| BRPT | FY2025 profit driven by the same one-off | Same "Gain from bargain purchase" 1,868.0 inside pre-tax 1,603.0 (without it -265.0). Net profit 1,615.6, owners only 489.8. No operating-profit line; Yahoo's -204.8 not verified. | [BRPT FY2025 statements](https://indopremier.com/xdir/news/LAPORAN%20KEUANGAN/2025/q4//BRPT_Q4_2025.pdf) (filing date not shown in the file) | Confirmed |
| AYAM | Reported profit against operating result: core loss | Amounts are in rupiah, not US$. Operating income -IDR 4.05bn (Yahoo -4.69bn), other income net +7.04bn (hatchery machine rental 5.87bn), pre-tax IDR 20.9m, net profit IDR 75.4m on sales of IDR 267.1bn. Yahoo's one-off 244.3m is the "Gain on sale of fixed assets" line. | [AYAM FY2025 statements](https://indopremier.com/xdir/news/LAPORAN%20KEUANGAN/2025/q4//AYAM_Q4_2025.pdf) (filing date not shown in the file) | Partly: operating loss confirmed (size differs); the one-off is real but tiny, and profit comes from rental income, so "core loss" is about break-even |

What this means for trusting the sweep. Yahoo's "unusual items" caught the real one-offs in all four cases where the
company reports them: the 1,868.0 bargain gain at TPIA and BRPT, the two gains at CUAN (to the exact figure), and the
fixed-asset gain at AYAM. The flag held for TPIA, BRPT and CUAN: their reported profit rests on gains, not on
operations. It did not hold for INDY, where the company shows a small positive core profit and the "core loss" is
Yahoo's own estimate. Yahoo's "operating income" is built from cost lines and is not the company's operating profit
(CUAN's is 239.1 against Yahoo's 25.3), so use pre-tax without the named gains, not "operating income". Core-loss
amounts are estimates: they depend on how the gain is taxed. Also label the period: the INDY liabilities and debt in
the sweep are the September 2026 quarter, not FY2025.

## What it does not show
- **No return evidence.** A high score did not earn anything in a test, because no test is possible with this data.
  In the event studies on IDX, [[Market Breadth]] decided whether a long entry paid, not the stock's quality.
- **Yahoo's lines, not the filings.** "One-off items" is Yahoo's "unusual items" field. It matched VIVA's audited
  figure, and Yahoo's operating income did not match VIVA's. Before a decision rests on a flag above, open the
  filing. The TPIA, CUAN, INDY, BRPT and AYAM figures were checked on 2026-11-26 (section above); the other flags
  were not.
- **One date, one fiscal year.** The sweep reads FY2025 and the two newest quarters as of 2026-11-25.
- **A growth company in its build-out fails several checks by design** (high core P/E, long debt payback). The flag
  says the price rests on future profit, not that the company is bad.
- **Liquid stocks only (88).** The other 890 listed stocks were not scored.

## Related
[[Bagger Readiness Score]] · [[Sector Contribution]] · [[Special Situations (PKPU)]] · [[IDX Stock Analysis Metrics]]
